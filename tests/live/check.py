"""Targeted Unix IPC smoke checks. Build both servers and CLIs first."""

import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ipc"))
import check as ipc


PLAY = {"target": "world", "world_id": "play"}
DOOR = {"target": "world", "world_id": "w4"}


def command(snapshot, key, **extra):
    return dict(
        target=snapshot["target"], world_id=snapshot["world_id"],
        expected_revision=snapshot["revision"], expected_observation=snapshot["observation"],
        content_generation=snapshot["content_generation"], idempotency_key=key, **extra,
    )


class LiveIPC(unittest.TestCase):
    def setUp(self):
        self.app = ipc.LocalIPC()
        self.app.setUp()
        self.addCleanup(self.app.doCleanups)
        self.cli = self.app.cli

    def test_project_and_isolated_run(self):
        self.app.start("release")
        play = self.cli("owner", "session.snapshot", PLAY)
        project = self.cli("a", "session.snapshot", ipc.SCOPE)
        self.cli("a", "edit.apply", dict(
            ipc.SCOPE, target="project", expected_revision=project["revision"],
            content_generation=project["content_generation"], idempotency_key="move",
            commands=[{"op": "component.set", "object": {"object_id": "root"},
                       "type": "Transform", "field": "position", "value": [3, 2, 1]}],
        ))
        project = self.cli("a", "session.snapshot", ipc.SCOPE)
        self.assertEqual(self.cli("owner", "session.snapshot", PLAY), play)
        opened = self.cli("owner", "world.open", command(
            play, "open", **ipc.SCOPE, expected_project_revision=project["revision"],
            project_content_generation=project["content_generation"],
        ))
        self.assertEqual(opened["objects"][0]["position"], [3, 2, 1])
        self.assertNotEqual(opened["cursor"]["generation"], play["cursor"]["generation"])
        self.cli("a", "world.observe", dict(PLAY, after=play["observation"]),
                 error="cursor.expired", status=5)
        live = self.cli("a", "session.snapshot", PLAY)
        run = self.cli("a", "run.start", dict(
            ipc.SCOPE, target="run", session_incarnation=live["observation"]["session_incarnation"],
            expected_revision=project["revision"], content_generation=project["content_generation"],
            idempotency_key="launch",
        ))
        self.assertEqual(run["objects"][0]["position"], [3, 2, 1])
        target = {"target": "run", "world_id": run["world_id"]}
        self.cli("b", "run.snapshot", target, error="run.missing", status=1)
        queued = self.cli("a", "run.queue", command(run, "queue", tick=1, action="use"))
        self.cli("a", "run.step", command(queued, "wrong", expected_actions=["drop"]),
                 error="run.input_mismatch", status=1)
        self.assertEqual(self.cli("a", "run.snapshot", target)["pending"], queued["pending"])
        stepped = self.cli("a", "run.step", command(queued, "step", expected_actions=["use"]))
        self.assertTrue(stepped["paused"])
        self.assertEqual((stepped["tick"], stepped["input_cursor"]), (1, 1))
        self.assertEqual(self.cli("a", "session.snapshot", PLAY), live)
        self.app.stop()

    def test_paused_door_step_and_restart(self):
        self.app.start("dev", development=True)
        project = self.cli("owner", "session.snapshot", ipc.SCOPE)
        play = self.cli("owner", "session.snapshot", PLAY)
        door = self.cli("owner", "world.open", command(
            play, "open", **ipc.SCOPE, expected_project_revision=project["revision"],
            project_content_generation=project["content_generation"], fixture="paused-door",
        ))
        pause = command(door, "pause")
        self.cli("owner", "debug.pause", pause, debug=True, error="capability.denied", status=4)
        paused = self.cli("debug", "debug.pause", pause, debug=True)
        queued = self.cli("debug", "debug.queue", command(paused, "queue", tick=91, action="use"),
                          debug=True)
        edited = self.cli("owner", "edit.apply", command(queued, "move", command={
            "op": "set", "object_id": queued["door"]["object_id"],
            "path": "transform.position", "value": [8, 0, 0],
        }))
        before = self.cli("a", "session.snapshot", DOOR)
        self.assertEqual((before["tick"], before["door"]["physics"]["position"]["x"]), (90, 2))
        self.cli("debug", "debug.step", command(edited, "abort", failure_phase="after_physics"),
                 debug=True, error="tick.failed", status=1)
        self.assertEqual(self.cli("a", "session.snapshot", DOOR), before)

        # Lose the committed Step reply. Retrying must recover it without advancing twice.
        step = command(before, "step")
        with self.app.connect() as stream:
            stream.sendall((self.app.directory / "debug.grant").read_bytes() +
                           ipc.request("debug.step", step))
            self.assertGreater(struct.unpack(">I", ipc.receive(stream, 4))[0], 0)
        done = self.cli("debug", "debug.step", step, debug=True)
        self.assertTrue(done["paused"])
        self.assertEqual((done["tick"], done["input_cursor"], done["physics_ticks"]), (91, 1, 1))
        self.assertEqual(done["door"]["physics"]["position"]["x"], 8)
        self.assertEqual(done["deliveries"], before["pending"])
        history = self.cli("a", "world.observe", dict(DOOR, after=before["observation"]))
        self.assertEqual([item["observation"] for item in history["items"]], [done["observation"]])
        prior = self.cli("a", "state.inspect", dict(
            DOOR, at={"revision": before["revision"], "observation": before["observation"]},
            objects=[before["door"]["object_id"]], paths=["physics.pose"],
        ))
        self.assertEqual(prior["items"][0]["fields"]["physics.pose"]["value"]["position"]["x"], 2)
        self.app.process.kill()
        self.app.process.wait(timeout=10)
        self.app.start("restarted", development=True)
        self.cli("debug", "debug.step", step, debug=True, error="session.restarted", status=1)
        self.assertEqual(self.cli("owner", "session.snapshot", ipc.SCOPE), project)
        fresh = self.cli("owner", "session.snapshot", PLAY)
        self.assertEqual(fresh["tick"], 0)
        self.assertNotEqual(fresh["objects"][0]["object_id"], play["objects"][0]["object_id"])
        self.app.stop()


if __name__ == "__main__":
    unittest.main()
