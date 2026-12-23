"""Opt-in wall-clock regressions. Uses the real compiler and takes about three minutes."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))


class BuildWait(unittest.TestCase):
    def test_delayed_success_then_compiler_timeout(self):
        temp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        project = base / "Slow"
        real = shutil.which("blood")
        self.assertIsNotNone(real)
        delay = base / "wait"
        calls = base / "calls"
        wrapper = base / "blood"
        wrapper.write_text(f"""#!{sys.executable}
import os, sys, time
if sys.argv[1:2] == ["--db"]:
    with open({str(calls)!r}, "a") as log:
        log.write("compile\\n")
    with open({str(delay)!r}) as gate:
        time.sleep(int(gate.read()))
os.execv({real!r}, [{real!r}, *sys.argv[1:]])
""")
        wrapper.chmod(0o700)
        env = dict(os.environ, PATH=str(base) + os.pathsep + os.environ["PATH"],
                   XDG_CONFIG_HOME=str(base / "config"))

        def run(*args, status=0):
            result = subprocess.run([BIN / "ichor", *args], capture_output=True, text=True,
                                    stdin=subprocess.DEVNULL, env=env, timeout=190)
            self.assertEqual(result.returncode, status, result.stderr)
            return result.stderr if status else result.stdout

        self.addCleanup(run, "close", project)
        endpoint = json.loads(run("new", project, "--template", "2d", "--headless", "--json"))["endpoint"]

        def builds():
            return json.loads(run("--endpoint", endpoint, "--json", "code.status",
                                  json.dumps({"project_id": project.name})))["result"]

        delay.write_text("35")
        start = time.monotonic()
        result = run("build", project)
        self.assertGreaterEqual(time.monotonic() - start, 35)
        status = builds()
        self.assertIsNone(status["candidate"])
        self.assertEqual(status["active"]["source_digest"], status["source_digest"])
        self.assertIn(status["active"]["build_digest"], result)

        delay.write_text("180")
        start = time.monotonic()
        failure = run("build", project, status=1)
        self.assertGreaterEqual(time.monotonic() - start, 119)
        self.assertIn("blood.timeout", failure)
        self.assertEqual(builds(), status)
        self.assertEqual(calls.read_text().splitlines(), ["compile", "compile"])


if __name__ == "__main__":
    unittest.main()
