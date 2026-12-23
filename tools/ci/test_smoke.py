"""Negative controls for the extracted-package smoke driver."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import smoke


class PackageSmoke(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.driver = smoke.Smoke(self.base)

    def test_private_commands(self):
        code = "import os; print(os.getcwd()); print(os.environ['HOME']); print(os.getenv('ICHOR_BIN_DIR'))"
        result = self.driver.command("isolation", sys.executable, "-c", code)
        self.assertEqual(result.splitlines(), [str(self.base / "work"), str(self.base / "home"), "None"])
        for command, timeout, failure in (
            ("import sys; print(sys.argv); sys.exit(1)", 10, "failed"),
            ("import time; time.sleep(30)", 0.1, "timed out"),
        ):
            with self.assertRaisesRegex(RuntimeError, failure) as error:
                self.driver.command("rpc", sys.executable, "-c", command, "private.grant", timeout=timeout)
            self.assertNotIn("private.grant", str(error.exception))

    def test_bad_response_still_closes_session(self):
        connection = json.dumps(dict(endpoint=str(self.base / "private.grant")))
        with patch.object(self.driver, "command", side_effect=[connection, "{}", ""]) as command:
            with self.assertRaisesRegex(RuntimeError, "status disagree"):
                with self.driver.session("ichor", self.base, "new"):
                    self.fail("unexpected session")
            command.assert_called_with("close", "ichor", "close", self.base, timeout=15)

    def test_failed_close_attempts_rpc_shutdown_and_still_fails(self):
        grant = self.base / "private.grant"
        grant.touch()
        connection = json.dumps(dict(endpoint=str(grant)))
        responses = [connection, "{}", RuntimeError("close failed"), ""]
        with patch.object(self.driver, "command", side_effect=responses) as command:
            with self.assertRaisesRegex(RuntimeError, "close failed"):
                with self.driver.session("ichor", self.base, "new"):
                    self.fail("unexpected session")
            command.assert_called_with("server.stop", "ichor", "--endpoint", grant, "--json",
                                       "server.stop", "{}", timeout=10)

    def test_incomplete_desktop(self):
        with self.assertRaisesRegex(RuntimeError, "both desktop"):
            smoke.run(self.base, self.base, None)

    def test_no_window_never_passes_as_gui(self):
        for probe in ("no-console", "no-metal", "unknown"):
            with self.subTest(probe=probe), patch.object(self.driver, "probe", return_value=probe), \
                    patch.object(self.driver, "command", side_effect=["ichor-editor", "ichor-player", ""]):
                if probe == "unknown":
                    with self.assertRaisesRegex(RuntimeError, "invalid window"):
                        self.driver.desktop(self.base, self.base, self.base, "")
                else:
                    result = self.driver.desktop(self.base, self.base, self.base, "")
                    self.assertEqual(result, f"not run ({probe})")

    def test_window_failure_terminates_process(self):
        with patch.object(self.driver, "probe", side_effect=["ready", "no-console"]), \
                patch.object(self.driver, "command", side_effect=["ichor-editor", "ichor-player", ""]), \
                patch("smoke.subprocess.Popen") as launch:
            process = launch.return_value.__enter__.return_value
            process.poll.return_value = None
            with self.assertRaisesRegex(RuntimeError, "did not open"):
                self.driver.desktop(self.base, self.base, self.base, "")
            process.terminate.assert_called_once()
            process.wait.assert_called_once_with(timeout=5)


if __name__ == "__main__":
    unittest.main()
