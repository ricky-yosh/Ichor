"""Regression tests for the read-only canonical contract projection."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
