"""Offline controls for the upstream viewer. Never open a submitted artifact."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from projection_scope import PENDING, SOUND_OWNER, reviewed_scope

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/projections/canonical-contracts"))
import viewer

MERGE, HEAD = "a" * 40, "b" * 40
GROUPS = [["SUPPORT-778"], ["RENDER-SNAP-777"], ["QUAL-09"]]


def fixture():
    """Small, synthetic graph with one example of every change and two shared IDs."""
    def row(owner, key, text):
        return [("docs/architecture/" + owner + ".md", f"| {key} | {text} |")]

    common = {
        "AG-DEBUG-001": row("tooling/agent-debug", "AG-DEBUG-001", "Pause at a safe point."),
        "SVC-UI-001": row("service-contracts", "SVC-UI-001", "Keep focus on the active control."),
    }
    left = {**common,
            "QUAL-09": row("delivery/qualification-design", "QUAL-09", "Old docking station."),
            "RENDER-SNAP-777": row("presentation/rendering-design", "RENDER-SNAP-777", "Silver Airlock")}
    right = {**common,
             "SUPPORT-778": row("tooling/copy-diagnostics", "SUPPORT-778", "Preview a local report."),
             "RENDER-SNAP-777": row("presentation/rendering-design", "RENDER-SNAP-777", "Amber Airlock")}
    return left, right


class ViewerTests(unittest.TestCase):
    def test_two_complete_public_sides_with_only_reviewed_fields(self):
        left, right = fixture()
        data = viewer.expected(MERGE, HEAD, left, right, GROUPS)
        for side, sha, original in [("before", MERGE, left), ("after", HEAD, right)]:
            snapshot = data[side]
            self.assertEqual(snapshot["provenance"]["revision"]["commit"], sha)
            self.assertEqual(snapshot["extraction"]["relationships"], [])
            self.assertEqual(snapshot["extraction"]["entities"], [
                dict(id=k, kind="contract", label=k, data=dict(owner=owner, definition=text))
                for k, [(owner, text)] in sorted(original.items())])

    def test_unchanged_and_removed_entries_cannot_bypass_policy(self):
        for key in ("AG-DEBUG-001", "QUAL-09"):
            for replacement in [
                ("docs/architecture/unreviewed.md", f"- {key} hidden"),
                ("docs/architecture/service-contracts.md", f"- {key} " + "x" * 8192),
                ("docs/architecture/service-contracts.md", f"- {key} bad\x00value"),
                ("docs/architecture/service-contracts.md", "- CONTENT-001 mismatch"),
                ("docs/architecture/service-contracts.md", f"- {key} row\nExtra prose"),
            ]:
                left, right = fixture()
                left[key] = [replacement]
                if key in right:
                    right[key] = [replacement]
                with self.subTest(key=key, path=replacement[0]), self.assertRaises(ValueError):
                    viewer.expected(MERGE, HEAD, left, right, GROUPS)
        left, right = fixture()
        left["UNREVIEWED-777"] = right["UNREVIEWED-777"] = [
            ("docs/architecture/service-contracts.md", "- UNREVIEWED-777 hidden")]
        with self.assertRaises(ValueError):
            viewer.expected(MERGE, HEAD, left, right, GROUPS)

    def test_owner_allowlist_covers_registry(self):
        registry = json.loads((ROOT / "PROGRESS/capabilities.json").read_text(encoding="utf-8"))
        present = (ROOT / SOUND_OWNER).is_file()
        reviewed_scope(registry["capabilities"], sound_present=present)
        owners = {r["contract_source"] for r in registry["capabilities"] if r["kind"] == "contracted"}
        self.assertEqual(viewer.OWNERS | ({SOUND_OWNER} if present else set()), owners)
        self.assertNotIn(SOUND_OWNER, viewer.OWNERS)
        # Check both gates independently, including removed and unchanged data.
        approved = "docs/architecture/service-contracts.md"
        for key, owner in ([("QUAL-09", SOUND_OWNER)] +
                           [(key, owner) for key in PENDING for owner in (SOUND_OWNER, approved)]):
            for sides in [(0,), (1,), (0, 1)]:
                snapshots = fixture()
                for side in sides:
                    snapshots[side][key] = [(owner, f"| {key} | Synthetic pending row |")]
                with self.subTest(key=key, owner=owner, sides=sides), self.assertRaises(ValueError):
                    viewer.expected(MERGE, HEAD, *snapshots, GROUPS)
