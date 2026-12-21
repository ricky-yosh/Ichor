"""Offline controls for the upstream viewer. Never open a submitted artifact."""
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from projection_scope import PENDING, SOUND_OWNER, reviewed_scope

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/projections/canonical-contracts"))
import viewer

MERGE, HEAD = "a" * 40, "b" * 40
GROUPS = [["SUPPORT-778"], ["RENDER-SNAP-777"], ["QUAL-09"]]
REAL = "Set ICHOR_PROJECTIONS_BIN to the reviewed Linux v0.5.0 executable"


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

    def test_publisher_checksums_and_both_workflow_pins(self):
        inputs = [f".github/projections/canonical-contracts/{name}.py"
                  for name in ("pages", "preview", "publish", "reports", "viewer")]
        inputs.append("PROGRESS/tools/contract_definitions.py")
        checksums = (ROOT / ".github/projections/pages.sha256").read_text().splitlines()
        self.assertEqual(checksums, [
            f"{hashlib.sha256((ROOT / name).read_bytes()).hexdigest()}  {name}" for name in inputs])
        for workflow in ("contract-projection", "contract-projection-pages"):
            text = (ROOT / f".github/workflows/{workflow}.yml").read_text()
            self.assertIn(viewer.BINARY_SHA256, text)
            self.assertIn("/v0.5.0/gh-projections-linux-amd64", text)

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

    def test_wrong_binary_never_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp, "binary")
            binary.write_bytes(b"wrong release")
            with patch.dict(os.environ, ICHOR_PROJECTIONS_BIN=str(binary)), \
                    patch.object(viewer.subprocess, "run") as run:
                with self.assertRaises(ValueError):
                    viewer.render(MERGE, HEAD, *fixture(), GROUPS)
                run.assert_not_called()

    @unittest.skipUnless(os.getenv("ICHOR_PROJECTIONS_BIN"), REAL)
    def test_real_viewer_rejects_shell_and_hidden_data_drift(self):
        html = viewer.render(MERGE, HEAD, *fixture(), GROUPS)
        with self.assertRaises(ValueError):
            viewer.embedded(html + b"extra")
        payload = re.search(rb'"document":"([A-Za-z0-9+/=]+)"', html)[1]
        compressed = base64.b64decode(payload)
        for bad in (compressed + gzip.compress(b""), compressed + b"\x00",
                    compressed[:3] + b"\x08" + compressed[4:10] + b"extra\x00" + compressed[10:]):
            with self.assertRaises(ValueError):
                viewer.embedded(html.replace(payload, base64.b64encode(bad)))
        for part in ("before", "after", "comparison", "duplicate"):
            def regenerate(*args, cwd, **kwargs):
                self.assertNotIn("--trust", args[0])
                self.assertEqual(set(kwargs["env"]), {"HOME", "TMPDIR", "PATH"})
                doc = json.loads(viewer.embedded(html))
                if part == "comparison":
                    doc[part]["steps"].append({"extra": "unapproved"})
                elif part != "duplicate":
                    doc[part]["extraction"]["entities"][0]["extra"] = "unapproved"
                raw = viewer.canonical(doc)
                if part == "duplicate":
                    raw = b'{"version":123,' + viewer.embedded(html)[1:]
                changed = base64.b64encode(compressed[:10] + gzip.compress(raw)[10:])
                Path(cwd, "index.html").write_bytes(html.replace(payload, changed))

            with self.subTest(part=part), patch.object(viewer.subprocess, "run", regenerate):
                with self.assertRaises(ValueError):
                    viewer.render(MERGE, HEAD, *fixture(), GROUPS)

    @unittest.skipUnless(os.getenv("ICHOR_PROJECTIONS_BIN"), REAL)
    def test_no_changes_still_has_everything(self):
        left, _ = fixture()
        html = viewer.render(MERGE, HEAD, left, left, [[], [], []])
        doc = json.loads(viewer.embedded(html))
        self.assertFalse(doc["comparison"]["changes"])
        self.assertEqual(len(doc["after"]["extraction"]["entities"]), len(left))
