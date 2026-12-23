"""Regression tests for the read-only canonical contract projection."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from projection_scope import PENDING, SOUND_OWNER, reviewed_scope

ROOT = Path(__file__).resolve().parents[2]
PROJECTION = ROOT / ".github/projections/canonical-contracts"


def projection_module(name):
    spec = importlib.util.spec_from_file_location(name, PROJECTION / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


extract = projection_module("extract").extract
summarize = projection_module("summary").summarize


class ProjectionTests(unittest.TestCase):
    def request(self, root, paths):
        file = root / "files.json"
        file.write_text(json.dumps(paths), encoding="utf-8")
        return {"protocolVersion": 0,
                "repository": {"root": str(root), "files": {"file": str(file)}}}

    def test_reads_examined_root_and_tracks_only_manifest_definitions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "docs/architecture/service-contracts.md"
            source.parent.mkdir(parents=True)
            source.write_text("| UI | `SVC-UI-001`: Fresh press. |\n", encoding="utf-8")
            other = source.parent / "untracked.md"
            other.write_text("- `OTHER-001`: Not part of the snapshot.\n", encoding="utf-8")
            document = extract(self.request(root, [source.relative_to(root).as_posix()]))
            [entry] = document["entities"]
            self.assertEqual(entry["id"], "SVC-UI-001")
            self.assertIn("Fresh press.", entry["data"]["definition"])
            self.assertEqual(entry["data"]["owner"], "docs/architecture/service-contracts.md")

    def test_projection_matches_registry_and_preview_allowlist(self):
        registry = json.loads((ROOT / "PROGRESS/capabilities.json").read_text(encoding="utf-8"))
        owners = [(key, row["contract_source"]) for row in registry["capabilities"]
                  for key in row["contract_ids"]]
        paths = [doc.relative_to(ROOT).as_posix() for doc in (ROOT / "docs/architecture").rglob("*.md")]
        with tempfile.TemporaryDirectory() as directory:
            request = self.request(Path(directory), paths)
            request["repository"]["root"] = str(ROOT)
            entries = extract(request)["entities"]
        self.assertCountEqual([(e["id"], e["data"]["owner"]) for e in entries], owners)
        public = reviewed_scope(registry["capabilities"], sound_present=(ROOT / SOUND_OWNER).is_file())
        preview = projection_module("preview")
        preview.validate([[key for key, _ in public], [], []])
        self.assertNotIn("SOUND", preview.FAMILIES)
        for key in PENDING:
            with self.subTest(key=key), self.assertRaises(ValueError):
                preview.validate([[key], [], []])

    def test_sound_review_is_all_or_nothing_and_exact(self):
        rows = [dict(id=f"CAP-{key}", group="CAP-SOUND", kind="contracted",
                     contract_source=SOUND_OWNER, contract_ids=[key], primary_milestone=milestone)
                for key, milestone in PENDING.items()]
        self.assertEqual(reviewed_scope(rows, sound_present=True), [])
        self.assertEqual(reviewed_scope([], sound_present=False), [])
        changes = [dict(id="CAP-SOUND-007"), dict(group="CAP-OTHER"), dict(kind="gap"),
                   dict(primary_milestone="M6"), dict(contract_source="docs/architecture/other.md"),
                   dict(contract_ids=["SOUND-007"]), dict(contract_ids=["SOUND-001", "QUAL-01"])]
        invalid = [rows[:-1], rows + rows[:1], []]
        invalid.extend([dict(rows[0], **change), *rows[1:]] for change in changes)
        for bad in invalid:
            with self.assertRaises(ValueError):
                reviewed_scope(bad, sound_present=True)
        with self.assertRaises(ValueError):
            reviewed_scope(rows, sound_present=False)

    def test_scope_ignores_index_mentions_blood_probes_and_linked_prose(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = {
                "docs/architecture/tooling/check.md": (
                    "- `AG-DEBUG-001` [case](case.md)\n  second line\n\n"
                    "  final paragraph\n\nOutside the item.\n- B-01 Toolchain"),
                "docs/architecture/tooling/case.md": "See AG-DEBUG-001.",
                "docs/architecture/tooling/agent-contract-map.md": "| AG-DEBUG-001 | index |",
                "PROGRESS/matrix.md": "| AG-DEBUG-001 | generated |",
                "PROGRESS/implementation.md": "| AG-DEBUG-001 | recorded |",
                "docs/research/fixture.md": "- RESEARCH-001 example",
            }
            for path, body in docs.items():
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text(body, encoding="utf-8")
            request = self.request(root, list(docs))
            [entry] = extract(request)["entities"]
            self.assertEqual(entry["id"], "AG-DEBUG-001")
            self.assertEqual(entry["data"]["definition"],
                             "- `AG-DEBUG-001` [case](case.md)\n  second line\n\n  final paragraph")
            (root / "docs/architecture/tooling/case.md").write_text("New steps.", encoding="utf-8")
            self.assertEqual(extract(request)["entities"], [entry])

    def test_duplicate_canonical_identity_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = []
            for name in ("a.md", "b.md"):
                relative = f"docs/architecture/{name}"
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("- `TEST-001`: same ID.\n", encoding="utf-8")
                paths.append(relative)
            with self.assertRaisesRegex(ValueError, "duplicate canonical contract: TEST-001"):
                extract(self.request(root, paths))

    def test_symlink_input_is_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            existing = root / "input.md"
            existing.write_text("- `TEST-001`: outside the canonical tree.\n", encoding="utf-8")
            link = root / "docs/architecture/source.md"
            link.parent.mkdir(parents=True)
            link.symlink_to(existing)
            with self.assertRaisesRegex(ValueError, "not a symlink"):
                extract(self.request(root, [link.relative_to(root).as_posix()]))

    def test_summary_validates_ids_and_never_includes_untrusted_prose(self):
        change = {"collection": "entities", "status": "modified", "id": "SVC-UI-001",
                  "summary": "[arbitrary PR prose](https://example.com)"}
        doc = {"format": "projections.comparison", "version": 0,
               "comparison": {"changes": [change]}}
        output = summarize(doc)
        self.assertIn("- Added: 0\n- Modified: 1 — `SVC-UI-001`\n- Removed: 0", output)
        self.assertNotIn("https://", output)
        change["id"] = "E2E-UI-001"
        self.assertIn("E2E-UI-001", summarize(doc))
        change["id"] = "SVC-UI-001`\n[link](https://example.com)"
        with self.assertRaisesRegex(ValueError, "unexpected canonical contract change"):
            summarize(doc)

    def test_large_summary_is_bounded_without_promising_a_download(self):
        changes = [dict(collection="entities", status="modified", id=f"CONTENT-{n:03d}")
                   for n in range(1, 22)]
        text = summarize(dict(format="projections.comparison", version=0,
                              comparison=dict(changes=changes)))
        self.assertIn("Modified: 21", text)
        self.assertIn("CONTENT-020", text)
        self.assertNotIn("CONTENT-021", text)
        self.assertNotIn("artifact", text.lower())


if __name__ == "__main__":
    unittest.main()
