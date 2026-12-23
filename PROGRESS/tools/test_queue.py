"""Integration checks for the generated implementation queue."""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class QueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name)
        for tree in ("docs", "PROGRESS"):
            shutil.copytree(ROOT / tree, cls.root / tree)
        shutil.copy2(ROOT / "README.md", cls.root)
        cls.progress = cls.root / "PROGRESS"
        cls.target = cls.progress / "queue.md"
        cls.expected = cls.target.read_text(encoding="utf-8")
        cls.architecture = cls.root / "docs/architecture"
        journeys = cls.expected.split("## Cross-stage journeys")[1].split("## Contracted work")[0]
        cls.routes = dict(re.findall(r"^\| \[([^]]+)\]\([^)]+\) \| ([^|]+) \|", journeys, re.M))

    def handoffs(self, name):
        return dict(step.split(" ", 1) for step in self.routes[name].split(" → "))

    def run_queue(self, *args, failure=None):
        command = [sys.executable, "-X", "warn_default_encoding", "-W", "error::EncodingWarning",
                   str(self.progress / "tools/queue.py"), *args]
        result = subprocess.run(command, cwd=self.root, capture_output=True, text=True, encoding="utf-8")
        if failure:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(failure, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)

    def replace(self, path, text):
        self.addCleanup(path.write_bytes, path.read_bytes())
        path.write_text(text, encoding="utf-8")

    def test_complete_primary_inventory_and_candidate_split(self):
        self.run_queue("--check")
        registry = json.loads((self.progress / "capabilities.json").read_text(encoding="utf-8"))
        inventory, candidates = self.expected.split("## Uncontracted candidates")
        stages = dict(re.findall(r"### (M\d+)\n(.*?)(?=### M|\Z)", inventory, re.S))
        scope, profiles = candidates.split("### Profile evidence gaps")
        self.assertNotIn("GAP-", inventory)
        self.assertEqual(Counter(re.findall(r"^\| [^|]+ \| (CAP-[^ ]+) \| \[", inventory, re.M)),
                         Counter(r["id"] for r in registry["capabilities"] if r["kind"] == "contracted"))
        for row in registry["capabilities"]:
            if row["kind"] == "contracted":
                key, = row["contract_ids"]
                self.assertIn(f"| {row['group']} | {row['id']} | [{key}](../{row['contract_source']}) |",
                              stages[row["primary_milestone"]])
            else:
                table = profiles if row["gap_type"] == "profile-evidence" else scope
                self.assertEqual(table.count(f"| {row['id']} |"), 1)

    def test_reuse_and_claim_specific_evidence_do_not_reorder_stages(self):
        self.assertIn("| [M7](#m7) | Target and release-candidate qualification | M4, M5 | M6 when", self.expected)
        self.assertIn("| [M4](#m4) | Source, content and package pipeline | M3 |", self.expected)
        self.assertIn("asset-workflow.md) | EXPORT-003 | CONTENT-001, CONTENT-002, CONTENT-003, "
                      "CONTENT-004, CONTENT-006, CONTENT-007, CONTENT-019, CONTENT-022,", self.expected)
        self.assertIn("QUAL-01, QUAL-04, QUAL-08, QUAL-09", self.expected)
        self.assertIn("M4 E2E-ASSET-003 → M5 E2E-RUN-007 → M6 GUI-UX-011", self.expected)
        self.assertIn("M3 SES-DEBUG-015 → M5 VER-RUN-002", self.expected)

    def test_game_routes_follow_the_fixture_table_and_save_trace(self):
        games = (self.architecture / "game-development-workflows.md").read_text(encoding="utf-8")
        fixtures = dict(re.findall(r"^\| (game-[^ ]+) \| (.+) \|", games, re.M))
        checks = {
            "game-2d-room-v1": {"M4": "pinned", "M5": "seeded room", "M6": "capture where required", "M7": "package"},
            "game-3d-arena-v1": {"M4": "prefab", "M5": "ramp and two shots", "M6": "camera", "M7": "install"},
            "game-shared-authoring-v1": {"M3": "two authenticated clients", "M4": "reimport", "M6": "editor parity"},
        }
        self.assertEqual(checks.keys(), fixtures.keys())
        for name, stages in checks.items():
            steps = self.handoffs(name)
            for stage, observation in stages.items():
                self.assertIn(observation, fixtures[name])
                self.assertIn(observation, steps[stage])
            self.assertEqual(list(steps), list(stages) + (["M8"] if "M7" in stages else []))
        trace = (self.architecture / "delivery/release-trace.md").read_text(encoding="utf-8")
        recovery = " ".join(trace.split("## M7 and M8")[1].split())
        saved = re.search(r"room a (.+?) and the arena a (.+?)\.", recovery)
        self.assertIn(saved[1], self.handoffs("game-2d-room-v1")["M8"])
        self.assertIn(saved[2], self.handoffs("game-3d-arena-v1")["M8"])

    def test_creator_routes_follow_the_source_checklist_by_stage(self):
        plan = (self.progress / "creator-workflows.md").read_text(encoding="utf-8")
        sections = dict(section.split("\n", 1) for section in plan.split("\n## ")[1:])
        self.assertEqual(set(sections), {"Point & Tell", "Playable previews", "Music authoring", "Evidence gates"})
        for title, body in sections.items():
            steps = self.handoffs("Authoring devices" if title == "Evidence gates" else title)
            # Only the milestone bullet and its indented lines describe ownership.
            # A later manual checklist can repeat the same ID without reassigning it.
            checks = re.findall(r"^- \*\*(M\d+(?:–M\d+)?)\.\*\* (.*(?:\n  .*)*)", body, re.M)
            self.assertEqual(list(steps), [stage for stage, _ in checks], title)
            for stage, check in checks:
                ids = r"\b(?:[A-Z][A-Z0-9]*-)+\d+(?:[–/]\d+)*\b"
                self.assertEqual(re.findall(ids, steps[stage]), re.findall(ids, check), (title, stage))

    def test_creator_ownership_drift_survives_matrix_refresh(self):
        path = self.progress / "capabilities.json"
        registry = json.loads(path.read_text(encoding="utf-8"))
        row = next(c for c in registry["capabilities"] if c["id"] == "CAP-SOUND-005")
        row["primary_milestone"] = "M4"
        self.replace(path, json.dumps(registry))
        gates_path = self.progress / "gates.json"
        gates = json.loads(gates_path.read_text(encoding="utf-8"))
        stages = {item["id"]: item["candidate_contracts"] for item in gates["milestones"]}
        stages["M6"].remove("SOUND-005")
        stages["M4"].append("SOUND-005")
        self.replace(gates_path, json.dumps(gates))
        matrix = self.progress / "matrix.md"
        self.addCleanup(matrix.write_bytes, matrix.read_bytes())
        subprocess.run([sys.executable, str(self.progress / "tools/render.py")], check=True, capture_output=True)
        self.run_queue(failure="Music authoring assigns SOUND-005 to the wrong stage M6")

    def test_m7_repeats_packaged_control_checks_from_m3(self):
        controls = (self.architecture / "tooling/agent-contract-map.md").read_text(encoding="utf-8")
        repeat = controls.split("- M7 checks")[1].split("Require [Blood]")[0]
        ids = r"\b(?:AG-DEBUG|SES-DEBUG|SUPPORT)-\d+(?:/\d+)*\b"
        expected = re.findall(ids, repeat)
        self.assertTrue(expected)
        self.assertEqual(re.findall(ids, self.handoffs("Jobs and diagnostics")["M7"]), expected)
        release = self.handoffs("Package and recovery")
        self.assertIn("QUAL-09", release["M7"])
        self.assertIn("E2E-PROD-001", release["M8"])

    def test_check_is_read_only_and_regeneration_ignores_work_log(self):
        work = self.progress / "work.md"
        work.write_text("Run in progress", encoding="utf-8")
        self.replace(self.target, "drift")
        self.run_queue("--check", failure="queue drift")
        self.assertEqual(self.target.read_text(encoding="utf-8"), "drift")
        self.run_queue()
        self.assertEqual(self.target.read_text(encoding="utf-8"), self.expected)
        self.assertEqual(work.read_text(encoding="utf-8"), "Run in progress")
        self.run_queue("--check")

    def test_reject_overlapping_prerequisites(self):
        path = self.progress / "gates.json"
        gates = json.loads(path.read_text(encoding="utf-8"))
        next(g for g in gates["milestones"] if g["id"] == "M7")["requires"].append("M6")
        self.replace(path, json.dumps(gates))
        self.run_queue(failure="ambiguous prerequisites for M7")
        self.assertEqual(self.target.read_text(encoding="utf-8"), self.expected)

    def test_reject_broken_checklist_and_scope_routes(self):
        path = self.progress / "geometry.md"
        self.replace(path, path.read_text(encoding="utf-8").replace("CAP-CONTENT-009", "CAP-CONTENT-999"))
        self.run_queue(failure="unknown leaf in geometry")
        path = self.progress / "scope-review.md"
        self.replace(path, path.read_text(encoding="utf-8").replace("GAP-STREAM", "GAP-WORLD"))
        self.run_queue(failure="scope-review differs")

    def test_owner_drift_and_unknown_reference_after_matrix_refresh(self):
        path = self.root / "docs/architecture/runtime/code-workflow.md"
        self.replace(path, path.read_text(encoding="utf-8").replace("QUAL-01/04/08/09", "QUAL-01/04/08/99"))
        self.run_queue(failure="matrix drift")
        matrix = self.progress / "matrix.md"
        self.addCleanup(matrix.write_bytes, matrix.read_bytes())
        subprocess.run([sys.executable, str(self.progress / "tools/render.py")], check=True, capture_output=True)
        self.run_queue(failure="unknown reference QUAL-99")


if __name__ == "__main__":
    unittest.main()
