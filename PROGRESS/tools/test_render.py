"""Regression checks for the documentation inventory renderer."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class RenderTests(unittest.TestCase):
    def test_multiline_definition_changes_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / "docs", root / "docs")
            shutil.copytree(ROOT / "PROGRESS", root / "PROGRESS")
            shutil.copy2(ROOT / "README.md", root / "README.md")
            renderer = root / "PROGRESS/tools/render.py"
            cmd = [sys.executable, str(renderer)]
            subprocess.run(cmd + ["--check"], check=True, capture_output=True)
            source = root / "docs/architecture/delivery/asset-workflow.md"
            original = source.read_text(encoding="utf-8")
            before = "without source tree, GUI, GPU, or audio device"
            after = "without source tree or GUI, but requiring GPU and audio device"
            self.assertIn(before, original)
            source.write_text(original.replace(before, after, 1), encoding="utf-8")
            stale = subprocess.run(cmd + ["--check"], capture_output=True, text=True)
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("matrix drift", stale.stderr)
            subprocess.run(cmd, check=True, capture_output=True)
            subprocess.run(cmd + ["--check"], check=True, capture_output=True)

    def test_renderer_uses_explicit_text_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / "docs", root / "docs")
            shutil.copytree(ROOT / "PROGRESS", root / "PROGRESS")
            shutil.copy2(ROOT / "README.md", root / "README.md")
            cmd = [sys.executable, "-X", "warn_default_encoding",
                   "-W", "error::EncodingWarning", str(root / "PROGRESS/tools/render.py")]
            subprocess.run(cmd + ["--check"], check=True, capture_output=True)
            subprocess.run(cmd, check=True, capture_output=True)
            subprocess.run(cmd + ["--check"], check=True, capture_output=True)

    def test_duplicate_milestone_ids_rejected_before_graph_construction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / "docs", root / "docs")
            shutil.copytree(ROOT / "PROGRESS", root / "PROGRESS")
            shutil.copy2(ROOT / "README.md", root / "README.md")
            path = root / "PROGRESS/gates.json"
            gates = json.loads(path.read_text(encoding="utf-8"))
            duplicate = dict(gates["milestones"][0], requires=["M8"])
            gates["milestones"].insert(0, duplicate)
            path.write_text(json.dumps(gates), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(root / "PROGRESS/tools/render.py"), "--check"],
                capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate gate IDs in milestones", result.stderr)

    def test_export_qualification_references_resolve(self):
        registry = json.loads((ROOT / "PROGRESS/capabilities.json").read_text(encoding="utf-8"))
        known = {contract_id for row in registry["capabilities"]
                 for contract_id in row["contract_ids"]}
        distribution = (ROOT / "docs/architecture/delivery/distribution.md").read_text(encoding="utf-8")
        refs = set(re.findall(r"\bQUAL-\d+\b", distribution))
        self.assertTrue({"QUAL-08", "QUAL-09"} <= refs)
        self.assertEqual(refs - known, set())


if __name__ == "__main__":
    unittest.main()
