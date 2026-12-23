"""Regression tests for the qualification runner's failure handling."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import run


class RunnerChecks(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "inputs").mkdir()
        shutil.copyfile(run.ROOT / "manifest.json", self.root / "inputs/manifest.json")
        self.runner = run.Run(self.root, self.root, self.root)

    def test_archive_marker_required_and_target_specific(self):
        binary = self.root / "blood"
        with self.assertRaisesRegex(ValueError, "missing installer checksum"):
            run.archive_digest(binary, "Darwin arm64")
        expected = run.PLAN["archives"]["Linux x86_64"]
        (self.root / ".archive-sha256").write_text(expected + "\n")
        with self.assertRaisesRegex(ValueError, "wrong release archive"):
            run.archive_digest(binary, "Darwin arm64")
        self.assertEqual(run.archive_digest(binary, "Linux x86_64"), expected)

    def test_failed_prerequisite_blocks_all_dependents(self):
        for gate in run.PLAN["expected"]:
            prior = {"setup": "fail"} if gate == "B-01" else {"setup": "pass", "B-01": "fail"}
            record = run.attempt(self.runner, gate, prior)
            self.assertEqual(record["outcome"], "skipped")
            self.assertEqual(record["log_range"], [])
        self.assertEqual(self.runner.index, 0)

    def test_timeout_retains_both_streams(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.runner.cmd("/bin/sh", "-c", "echo start; echo detail >&2; exec sleep 20", timeout=1)
        record = json.loads((self.runner.logs / "001-setup.json").read_text())
        self.assertTrue(record["timed_out"])
        self.assertIsNone(record["exit"])
        self.assertEqual(record["stdout"], "start\n")
        self.assertEqual(record["stderr"], "detail\n")
        self.assertGreater(record["ended_ns"], record["started_ns"])


if __name__ == "__main__":
    unittest.main()
