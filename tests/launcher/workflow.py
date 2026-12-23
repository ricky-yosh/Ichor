"""Exercise build, authored play and release packaging with the installed launcher."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))


class Workflow(unittest.TestCase):
    def command(self, verb, *args, status=0):
        result = subprocess.run([BIN / "ichor", verb, self.project, *args], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, status, result.stderr)
        if verb in ("build", "play", "package"):
            self.assertNotIn(".grant", result.stdout + result.stderr)
        return result.stderr if status else result.stdout

    def test_trusted_project(self):
        tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve() / "Maze Studio"
        self.addCleanup(subprocess.run, [BIN / "ichor", "close", self.project], capture_output=True, timeout=15)
        self.command("new", "--headless")
        self.assertIn("ichor build", self.command("play", "--actions", "a", status=1))
        self.assertIn("Active development build", self.command("build"))
        self.assertIn("WASD", self.command("play", "--actions", "x", status=2))
        play = self.command("play", "--player", "root", "--actions", "ddwwdddd")
        self.assertIn("Exit reached!", play)
        row = next(line for line in play.splitlines() if line.startswith("Tick 8 "))
        self.assertEqual(json.loads(row.split("Position ", 1)[1]), [6, -2, 0])

        # Reconcile an explicit source change for the release, and verify the
        # exact on-disk artifact rather than relying on the launcher's output.
        source = self.project / "src/game.blood"
        source.write_text(source.read_text() + "\n// Ready for release.\n")
        self.command("package", "--license", "CC0", status=2)
        output = self.command("package", "--license", "CC0", "--notice", "Maze Studio example")
        self.assertIn("Active release build", output)
        self.assertIn("Export job ", output)
        digest = re.search(r"^Package ([0-9a-f]{64})$", output, re.MULTILINE)[1]
        package = self.project / ".ichor/exports" / digest
        manifest = (package / "manifest.json").read_bytes()
        self.assertEqual(hashlib.sha256(manifest).hexdigest(), digest)
        build = json.loads(manifest)["build"]
        self.assertEqual(build["project_id"], self.project.name)
        self.assertEqual(build["profile"], "release")
        self.assertEqual(hashlib.sha256((package / "game").read_bytes()).hexdigest(), build["build_digest"])
        self.assertIn("Maze Studio example", (package / "NOTICE.txt").read_text())

        self.command("close")
        self.command("open", "--headless")
        self.assertIn("--trust-code", self.command("build", status=5))


if __name__ == "__main__":
    unittest.main()
