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

    def test_headless_verification_does_not_require_visual_decision(self):
        gates = json.loads((ROOT / "PROGRESS/gates.json").read_text(encoding="utf-8"))
        milestones = {gate["id"]: gate for gate in gates["milestones"]}
        decisions = {decision["id"] for decision in gates["decisions"]}
        self.assertTrue({"P1.2a", "P1.2b"} <= decisions)
        self.assertIn("P1.2a", milestones["M5"]["decision_refs"])
        self.assertIn("P1.2b", milestones["M6"]["decision_refs"])
        self.assertIn("M5", milestones["M6"]["requires"])
        self.assertNotIn("M6", milestones["M7"]["requires"])
        for mid in ("M0", "M1", "M2", "M3", "M4", "M5", "M7"):
            self.assertNotIn("P1.2b", milestones[mid]["decision_refs"])
        self.assertIn("E2E-RUN-006", milestones["M6"]["candidate_contracts"])
        self.assertIn("SES-CONVERGE-012", milestones["M6"]["candidate_contracts"])
        self.assertIn("SVC-UI-001", milestones["M5"]["candidate_contracts"])
        startup = next(edge for edge in gates["integration_relations"]
                       if edge["consumer"] == "E2E-UI-001")
        self.assertIn("GUI-UX-001", startup["consumes"])
        self.assertNotIn("SVC-UI-001", startup["consumes"])
        self.assertFalse(any(cid.startswith("VER-VIS-")
                             for cid in milestones["M5"]["candidate_contracts"]))

    def test_conceptual_milestone_does_not_require_toolchain(self):
        gates = json.loads((ROOT / "PROGRESS/gates.json").read_text(encoding="utf-8"))
        milestones = {gate["id"]: gate for gate in gates["milestones"]}
        self.assertIn("D-TARGET-DEVICE", milestones["M0"]["decision_refs"])
        self.assertEqual(milestones["M0"]["qualification_refs"], [])
        self.assertEqual(milestones["M0"]["required_probes"], [])
        self.assertEqual(milestones["M0"]["claim_specific_probes"], [])
        self.assertEqual(milestones["M1"]["qualification_refs"], ["Q0", "Q1"])
        self.assertIn("B-01", milestones["M1"]["required_probes"])
        self.assertIn("M0", milestones["M1"]["requires"])

    def test_open_questions_reach_a_milestone_review(self):
        gates = json.loads((ROOT / "PROGRESS/gates.json").read_text(encoding="utf-8"))
        questions = {path.relative_to(ROOT).as_posix()
                     for path in (ROOT / "docs/open-questions").rglob("*.md")
                     if path.name != "README.md"}
        routed = {ref for gate in gates["milestones"] for ref in gate["decision_refs"]}
        sources = set()
        for decision in gates["parallel_decisions"]:
            self.assertIn(decision["id"], routed)
            sources.add(decision["source"])
        self.assertEqual(questions, {s for s in sources if s.startswith("docs/open-questions/")})

    def test_qualification_input_approval_precedes_result_signoff(self):
        gates = json.loads((ROOT / "PROGRESS/gates.json").read_text(encoding="utf-8"))
        milestones = {gate["id"]: gate for gate in gates["milestones"]}
        decisions = {decision["id"] for decision in gates["decisions"]}
        self.assertTrue({"P1.4a", "P1.4b"} <= decisions)
        self.assertIn("P1.4a", milestones["M7"]["decision_refs"])
        self.assertNotIn("P1.4b", milestones["M7"]["decision_refs"])
        self.assertIn("P1.4b", milestones["M8"]["decision_refs"])
        self.assertIn("M7", milestones["M8"]["requires"])
        for mid in ("M0", "M1", "M2", "M3", "M4", "M5", "M6"):
            self.assertNotIn("P1.4b", milestones[mid]["decision_refs"])

    def test_support_profiles_reuse_headless_owners(self):
        gates = json.loads((ROOT / "PROGRESS/gates.json").read_text(encoding="utf-8"))
        milestones = {gate["id"]: gate for gate in gates["milestones"]}
        owners = {"AG-DEBUG-001", "SES-DEBUG-011", "SUPPORT-001", "SUPPORT-002"}
        self.assertLessEqual(owners, set(milestones["M3"]["candidate_contracts"]))
        for mid in ("M3", "M7"):
            self.assertIn("D-LOCAL-DIAGNOSTICS", milestones[mid]["decision_refs"])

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
