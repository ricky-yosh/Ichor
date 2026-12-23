"""Drive the editable Scene@2 games through the ordinary client and server."""

import json
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace

live = SimpleNamespace(**runpy.run_path(str(Path(__file__).resolve().parents[1] / "live" / "check.py")))


class Journeys(unittest.TestCase):
    def launch(self, template):
        self.app = live.gamecode.GameCode()
        self.app.setUp()
        self.addCleanup(self.app.doCleanups)
        self.app.start(template)
        call = self.app.cli
        project = call("project.create", dict(live.gamecode.CREATE, template=template))
        args = self.app.build_args(project, "build")
        build = call("code.build", args)
        call("code.restart", self.app.restart_args(args, build))
        scene = call("session.snapshot", live.gamecode.SCENE)
        world = call("session.snapshot", live.PLAY)
        self.run_state = call("run.start_authored", dict(
            live.ipc.SCOPE, target="run", object_id="root", build_digest=build["build_digest"],
            expected_revision=scene["revision"], content_generation=scene["content_generation"],
            session_incarnation=world["observation"]["session_incarnation"], idempotency_key="start",
        ))

    def play(self, *actions):
        tick = self.run_state["tick"]
        request = live.command(self.run_state, f"play-{tick}", actions=list(actions))
        self.run_state = self.app.cli("run.play", request)
        game = self.run_state["authored"]["game"]
        self.assertEqual(game["tick"], tick + len(actions))
        self.assertTrue(game["hud"])
        self.actors = {actor["id"]: actor for actor in game["actors"]}
        self.events = [event["name"] for event in game["events"]]
        self.hits = {hit["id"]: hit["actor"] for hit in game["hits"]}
        return json.loads(game["data"])

    def capture(self):
        view = dict(width=320, height=180)
        picture = self.app.cli("run.render", dict(live.at_snapshot(self.run_state), view=view))
        self.assertEqual(picture["origin"]["tick"], self.run_state["tick"])
        return picture["sha256"]

    def close(self):
        self.app.cli("run.close", live.command(self.run_state, "close"))
        self.app.stop()

    def test_vault(self):
        self.launch("roguelike")
        self.play(1, 1)
        self.assertEqual(self.hits["tile"], "game-key")
        self.assertEqual(self.play(1)["keys"], 1)
        self.assertIn("pickup", self.events)
        self.assertFalse(self.actors["game-key"]["visible"])
        self.play(1, 1)
        self.assertIn("damage", self.events)
        self.assertEqual(self.actors["root"]["health"], 2)
        self.play(1, 1, 1, 5)
        self.assertIn("victory", self.events)
        self.assertEqual(self.play(0)["floor"], 2)
        self.assertIn("enter", self.events)
        self.assertTrue(self.actors["game-key"]["visible"])
        self.play(7, 1, 1, 1, 1, 0, 0, 0)
        self.assertIn("death", self.events)
        self.assertEqual(self.play(7)["keys"], 0)
        self.assertEqual(self.actors["root"]["health"], 3)
        self.assertIn("restart", self.events)
        self.close()

    def test_ridge(self):
        self.launch("shooter")
        self.play(4)
        self.assertEqual(self.hits["shot"], "game-pillar")
        blocked = self.capture()
        self.play(0)
        self.assertIn("blocked", self.events)
        self.assertEqual(self.actors["game-target"]["health"], 1)
        self.play(-3, -3, -3, 1, 1, 9)
        self.assertEqual(self.actors["root"]["position"], [2, -2.4, 3])
        self.play(4)
        self.assertEqual(self.hits["shot"], "game-target")
        self.assertNotEqual(self.capture(), blocked)
        self.play(0)
        self.assertEqual(self.events, ["hit", "damage", "victory"])
        self.assertEqual(self.actors["game-target"]["health"], 0)
        self.play(7)
        self.assertEqual(self.actors["game-target"]["health"], 1)
        self.close()


if __name__ == "__main__":
    unittest.main()
