"""E2E-CODE-004 through the disposable server and protected debug CLI."""

import json
import os
import select
import subprocess
import unittest

import game_fixture as game


METHODS = ["debug.source." + name for name in ("status", "breakpoint", "clear", "run")]


class SourceDebug(unittest.TestCase):
    def setUp(self):
        self.local = game.GameCode()
        self.local.setUp()
        self.addCleanup(self.local.doCleanups)

    def start(self, trusted):
        local = self.local
        local.session = local.root / ("trusted" if trusted else "disabled")
        args = [game.BUILD / "ichord-dev", "--session", local.session,
                "--project", local.root / "disposable.db", "--disposable"]
        if trusted:
            args.extend(["--trusted-source", local.source])
        local.server = subprocess.Popen(args, cwd=local.root, stdin=subprocess.DEVNULL,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(local.reap, local.server)
        self.assertTrue(select.select([local.server.stdout], [], [], 30)[0], "startup timeout")
        self.assertEqual(local.server.stdout.readline(), b"ready\n")

    def debug(self, method, params, *, writer="debug", errors=()):
        local = self.local
        grant = local.session / f"{writer}.grant"
        result = subprocess.run([game.BUILD / "ichor-debug", "--endpoint", grant,
                                 "--json", method, json.dumps(params)], timeout=30, cwd=local.root,
                                stdin=subprocess.DEVNULL, capture_output=True)
        secret = grant.read_bytes()[-32:]
        for private in (secret, secret.hex().encode(), bytes(local.root), b"lldb.debugger",
                        b"lldb.SBDebugger", b"ICHOR_DEBUG_RESULT", b"blood$game_"):
            self.assertFalse(private in result.stdout + result.stderr, "private debug data exposed")
        doc = json.loads(result.stdout)
        if "error" in doc:
            self.assertNotEqual(result.returncode, 0)
            code = doc["error"]["data"]["code"]
            self.assertIn(code, errors)
            return code
        self.assertEqual(result.returncode, 0)
        return doc["result"]

    def test_source_debug(self):
        ids = {"ids": METHODS}
        self.start(False)
        self.assertFalse(self.debug("control.discover", ids)["entries"])
        self.assertEqual(self.debug(METHODS[0], game.PROJECT, errors=["capability.denied"]), "capability.denied")
        self.local.stop()

        self.start(True)
        self.assertFalse(self.local.cli("control.discover", ids)["entries"])
        self.assertEqual(self.debug(METHODS[0], game.PROJECT, writer="owner", errors=["capability.denied"]),
                         "capability.denied")
        self.assertCountEqual([op["id"] for op in self.debug("control.discover", ids)["entries"]], METHODS)
        project = self.local.cli("project.create", game.CREATE)
        args = self.local.build_args(project, "debug")
        build = self.local.compile(args)
        self.local.cli("code.restart", self.local.restart_args(args, build))
        original = self.local.cli("session.snapshot", game.SCENE)
        current = self.debug("debug.source.status", game.PROJECT)
        self.assertEqual(current["debug_status"], "ready")
        self.assertEqual(current["symbol_digest"], build["symbol_digest"])
        self.assertEqual(current["sources"][0]["file"], "src/game.blood")
        pin = dict(game.PROJECT, source_digest=build["source_digest"], build_digest=build["build_digest"])
        point = dict(pin, source_id=current["sources"][0]["source_id"], line=4)
        bound = self.debug("debug.source.breakpoint", point, errors=["debug.unavailable"])
        if isinstance(bound, str):
            self.local.stop()
            return self.unavailable(bound)
        self.assertEqual(bound["breakpoint"]["function"], "game.advance")
        self.assertEqual(self.debug("debug.source.breakpoint", dict(point, line=5),
                                    errors=["debug.unbound"]), "debug.unbound")
        self.assertEqual(self.debug("debug.source.status", game.PROJECT)["breakpoint"], bound["breakpoint"])
        launch = dict(pin, frame=game.FRAME, actions=["inspect", "step", "continue"])
        self.assertEqual(self.debug("debug.source.run", dict(launch, command="unsafe"),
                                    errors=["validation.failed"]), "validation.failed")
        report = self.debug("debug.source.run", launch, errors=["debug.launch_failed", "debug.launch_denied"])
        if not isinstance(report, str):
            self.assertEqual(report["debug_status"], "exited")
            stops = report["stops"]
            self.assertEqual([stop["reason"] for stop in stops], ["breakpoint", "paused", "step", "exited"])
            self.assertEqual(stops[0]["stack"][0]["line"], 4)
            self.assertGreater(stops[2]["stack"][0]["line"], 4)
            self.assertIn(stops[1]["locals_status"], ["available", "unavailable", "optimized_out"])
            self.assertEqual([event["action"] for event in report["trace"][-4:]],
                             ["launch", "inspect", "step", "continue"])
            # Relaunch on the same binding. Each LLDB session must consume all
            # its own stop events, including the source step before exit.
            again = self.debug("debug.source.run", launch)
            self.assertEqual(again["debug_status"], "exited")
            self.assertEqual([(s["action"], s["reason"], s["stack"]) for s in again["stops"]],
                             [(s["action"], s["reason"], s["stack"]) for s in stops])
        self.assertEqual(self.local.cli("session.snapshot", game.SCENE), original)
        self.assertIsNone(self.debug("debug.source.clear", game.PROJECT)["breakpoint"])
        self.assertEqual(self.debug("debug.source.run", launch, errors=["debug.breakpoint_missing"]),
                         "debug.breakpoint_missing")
        release_args = self.local.build_args(project, "optimized", profile="release")
        release = self.local.compile(release_args)
        self.local.cli("code.restart", self.local.restart_args(release_args, release))
        self.assertEqual(self.debug("debug.source.status", game.PROJECT, errors=["debug.optimized"]),
                         "debug.optimized")
        self.local.stop()
        self.local.start("shipping")
        self.assertFalse(self.local.cli("control.discover", ids)["entries"])
        self.assertEqual(self.debug(METHODS[0], game.PROJECT, writer="owner", errors=["method.unknown"]),
                         "method.unknown")
        self.local.stop()
        if isinstance(report, str):
            self.unavailable(report)

    def unavailable(self, code):
        if os.environ.get("ICHOR_REQUIRE_SOURCE_DEBUG") == "1":
            self.fail(code)
        self.skipTest(f"host did not allow an LLDB session ({code})")


if __name__ == "__main__":
    unittest.main()
