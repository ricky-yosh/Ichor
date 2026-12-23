"""Check local player controls against the ordinary CLI and project server."""

import json
import os
from pathlib import Path
import select
import subprocess
import tempfile
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))
PROJECT = {"project_id": "p-demo"}
START = dict(PROJECT, expected_revision=0, content_generation="cg-1")


class PlayerSession(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="player-", dir="/tmp")
        self.addCleanup(folder.cleanup)
        base = Path(folder.name).resolve()
        self.session, self.db = base / "session", base / "project.db"
        server = subprocess.Popen(
            [BIN / "ichord", "--session", self.session, "--project", self.db],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.addCleanup(self.stop, server)
        self.assertTrue(select.select([server.stdout], [], [], 30)[0], "startup timeout")
        self.assertEqual(server.stdout.readline(), b"ready\n")

    @staticmethod
    def stop(server):
        if server.poll() is None:
            server.kill()
        server.communicate(timeout=15)

    def call(self, method, params, writer="a", error=None):
        call = subprocess.run(
            [BIN / "ichor", "--endpoint", self.session / f"{writer}.grant",
             "--json", method, json.dumps(params)],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
        )
        doc = json.loads(call.stdout)
        self.assertEqual((doc["operation"], doc["jsonrpc"], doc["id"]), (method, "2.0", 1))
        if error:
            self.assertNotEqual(call.returncode, 0)
            self.assertNotIn("result", doc)
            self.assertEqual(doc["error"]["data"]["code"], error)
            return
        self.assertEqual(call.returncode, 0, doc.get("error"))
        return doc["result"]

    def start(self, **options):
        self.view = self.call("player.start", dict(START, **options))
        self.scope = dict(PROJECT, run_id=self.view["run_id"])

    def step(self, kind, **event):
        self.request = dict(self.scope, expected_tick=self.view["tick"], event=dict(kind=kind, **event))
        self.view = self.call("player.step", self.request)
        return self.view

    def test_private_inventory_and_terminal(self):
        methods = ["player.start", "player.inspect", "player.step", "player.replay"]
        found = self.call("control.discover", {"ids": methods})
        self.assertCountEqual([item["id"] for item in found["entries"]], methods)
        before = self.db.read_bytes()
        self.start(locale="ja")
        self.assertEqual(self.view["focus"], "stack")
        self.assertEqual(self.view["events"], [])
        self.assertEqual(self.view["audio"], {"status": "none", "error": "", "intents": []})
        use = self.view["controls"][1]
        self.assertEqual((use["role"], use["label"], use["accessible_label"]), ("button", "使う", "回復薬を使う"))
        self.assertTrue({"device", "profile", "writer", "cursor_key", "layout"}.isdisjoint(self.view))
        for writer in ["owner", "b"]:
            self.call("player.inspect", self.scope, writer, "player.missing")
        for writer in ["agent", "viewer"]:
            self.call("player.inspect", self.scope, writer, "capability.denied")

        self.step("press", route="keyboard", control="tab")
        self.assertEqual(self.view["focus"], "use")
        self.step("press", route="controller", control="a")
        self.assertEqual((self.view["health"], self.view["potions"]), (75, 1))
        self.assertEqual(self.view["events"], [
            {"name": "item.used", "id": 2, "tick": 2, "previous_focus": "use", "focus": "use"}
        ])
        self.assertEqual(self.view["audio"], {"status": "disabled", "error": "", "intents": []})
        self.assertEqual(self.call("player.step", self.request), self.view)
        self.assertEqual(self.view["actions"][0]["target"], "potion-stack")
        self.step("press", route="keyboard", control="escape")
        self.assertEqual(self.view["surface"], "game")
        self.step("idle")
        self.assertFalse(self.view["wave_held"])
        self.assertIn({"route": "controller", "control": "a", "consumed": True}, self.view["held"])
        self.step("release", route="controller", control="a")
        self.assertEqual(self.view["actions"], [])
        self.step("press", route="controller", control="a")
        self.assertEqual((self.view["waves"], self.view["wave_held"]), (1, True))
        self.assertEqual(self.view["events"][0]["name"], "player.wave")
        self.step("disconnect", route="controller")
        self.assertEqual(self.view["events"], [])
        self.assertEqual(self.view["audio"]["status"], "none")
        self.assertEqual(self.view["actions"][0]["edge"], "neutral")
        self.assertFalse(self.view["wave_held"])
        self.assertEqual(self.call("player.replay", self.scope), dict(self.view, replayed=True))

        prior = self.scope
        self.start(surface="terminal")
        self.call("player.inspect", prior, error="player.missing")
        instance = self.view["instance"]
        point = dict(route="pointer", control="primary", instance=instance, x=use["x"] + 2, y=use["y"] + 2)
        self.step("press", **point)
        self.step("block", instance=instance)
        self.assertEqual(self.step("release", **point)["actions"], [])
        self.step("unblock", instance=instance)
        self.step("press", **point)
        self.step("release", **point)
        self.assertEqual((self.view["health"], self.view["potions"]), (75, 1))
        self.step("hide", control="use", instance=instance)
        self.assertEqual(self.view["focus"], "close")
        self.step("show", control="use", instance=instance)
        self.step("press", route="keyboard", control="up")
        self.assertEqual(self.view["focus"], "use")
        self.step("activate", route="assistive", control="use", instance=instance)
        self.assertEqual((self.view["health"], self.view["potions"]), (100, 0))
        self.assertEqual(self.view["events"], [
            {"name": "item.used", "id": self.view["tick"], "tick": self.view["tick"],
             "previous_focus": "use", "focus": "close"}
        ])
        self.assertFalse(self.view["controls"][1]["enabled"])
        self.assertEqual(self.call("player.replay", self.scope), dict(self.view, replayed=True))
        self.assertEqual(self.db.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
