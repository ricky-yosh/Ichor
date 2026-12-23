"""Targeted Unix IPC smoke checks. Build both servers and CLIs first."""

import base64
import hashlib
import runpy
import struct
import unittest
from pathlib import Path
from types import SimpleNamespace


def harness(name):
    return SimpleNamespace(**runpy.run_path(str(Path(__file__).resolve().parents[1] / name / "check.py")))


ipc = harness("ipc")
gamecode = harness("gamecode")


PLAY = {"target": "world", "world_id": "play"}
DOOR = {"target": "world", "world_id": "w4"}


def at_snapshot(snapshot):
    return dict(
        target=snapshot["target"], world_id=snapshot["world_id"],
        expected_revision=snapshot["revision"], expected_observation=snapshot["observation"],
        content_generation=snapshot["content_generation"],
    )


def command(snapshot, key, **extra):
    return dict(at_snapshot(snapshot), idempotency_key=key, **extra)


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


class AuthoredIPC(unittest.TestCase):
    def test_scene_game_checkpoint_and_spawned_picks(self):
        app = gamecode.GameCode()
        app.setUp()
        self.addCleanup(app.doCleanups)
        app.start("scene-game")
        source = app.cli("project.create", dict(gamecode.CREATE, template="roguelike"))
        args = app.build_args(source, "game-build")
        build = app.cli("code.build", args)
        app.cli("code.restart", app.restart_args(args, build))
        project = app.cli("session.snapshot", gamecode.SCENE)
        shared = app.cli("session.snapshot", PLAY)
        start = app.cli("run.start_authored", dict(
            ipc.SCOPE, target="run", object_id="root", build_digest=build["build_digest"],
            session_incarnation=shared["observation"]["session_incarnation"],
            expected_revision=project["revision"], content_generation=project["content_generation"],
            idempotency_key="open",
        ))
        target = {"target": "run", "world_id": start["world_id"]}
        app.cli("run.snapshot", target, writer="a", error="run.missing")
        initial = app.cli("run.snapshot", target)
        failed = app.cli("run.play", command(start, "bad", actions=[1, 999]),
                         error="game.unknown_action")
        self.assertEqual(failed["attempted_tick"], 2)
        self.assertEqual(app.cli("run.snapshot", target), initial)

        first = app.cli("run.play", command(start, "enter", actions=[1]))
        game = first["authored"]["game"]
        self.assertEqual((game["tick"], first["tick"], first["input_cursor"]), (1, 1, 1))
        self.assertTrue(game["hud"])
        actors = {actor["id"]: actor for actor in game["actors"]}
        objects = {obj["source_id"]: obj for obj in first["objects"]}
        self.assertEqual(actors.keys(), objects.keys())
        self.assertEqual(actors["root"]["position"], first["player"]["position"])
        view = {"width": 256, "height": 160}
        image = app.cli("run.render", dict(at_snapshot(first), view=view))
        self.assertEqual(image["origin"]["tick"], 1)
        door = actors["game-door"]
        pick = app.cli("run.render", dict(at_snapshot(first), pick={"x": 128, "y": 80},
                       view=dict(view, x=door["position"][0], y=door["position"][1], zoom=16)))
        self.assertEqual(pick["pick"]["object_id"], objects["game-door"]["object_id"])

        save = command(first, "save", name="entry")
        app.cli("run.checkpoint", save, writer="a", error="capability.denied")
        saved = app.cli("run.checkpoint", save)
        later = app.cli("run.play", command(saved, "walk", actions=[1, 1]))
        capture = at_snapshot(later)
        app.cli("run.recording", capture, writer="a", error="capability.denied")
        trace = app.cli("run.recording", capture)
        self.assertEqual([tick["code"] for tick in trace["ticks"]], [1, 1, 1])
        self.assertEqual(trace["build_digest"], build["build_digest"])
        verify = command(later, "verify", sha256=trace["sha256"], event_tick=1)
        app.cli("run.replay", command(later, "wrong", sha256="0" * 64), error="replay.stale")
        before = app.cli("run.snapshot", target)
        app.rpc("run.replay", verify, drop=True)
        self.assertEqual(app.cli("run.snapshot", target), before)
        rewind = command(later, "back", name="entry")
        app.rpc("run.rewind", rewind, drop=True)
        restored = app.cli("run.rewind", rewind)
        self.assertEqual(restored["authored"]["game"], game)
        self.assertEqual(restored["world_id"], first["world_id"])
        self.assertNotEqual(restored["observation"]["epoch"], first["observation"]["epoch"])
        self.assertNotEqual(restored["player"]["object_id"], first["player"]["object_id"])
        branch = app.cli("run.recording", at_snapshot(restored))
        self.assertEqual(branch["ticks"], trace["ticks"][:1])
        verified = app.cli("run.replay", verify)
        self.assertEqual(verified["verified_ticks"], 3)
        self.assertEqual(verified["final_digest"], trace["ticks"][-1]["digest"])
        self.assertEqual(verified["moment"]["tick"], 1)
        self.assertEqual(verified["moment"]["events"], game["events"])
        self.assertEqual(verified["moment"]["build_digest"], build["build_digest"])
        app.cli("run.replay", dict(verify, event_tick=2), error="idempotency.reused")
        repeated = app.cli("run.play", command(restored, "again", actions=[1, 1]))
        self.assertEqual(app.cli("run.recording", at_snapshot(repeated)), trace)
        self.assertEqual(repeated["authored"]["game"], later["authored"]["game"])
        self.assertEqual(app.cli("session.snapshot", PLAY), shared)
        app.cli("run.close", command(repeated, "end"))
        app.stop()

    def test_starter_render(self):
        app = gamecode.GameCode()
        app.setUp()
        self.addCleanup(app.doCleanups)
        app.start("starter")
        source = app.cli("project.create", gamecode.CREATE)
        args = app.build_args(source, "build")
        build = app.cli("code.build", args)
        app.cli("code.restart", app.restart_args(args, build))
        project = app.cli("session.snapshot", gamecode.SCENE)
        play = app.cli("session.snapshot", PLAY)
        run = app.cli("run.start_authored", dict(
            ipc.SCOPE, target="run", object_id="root", build_digest=build["build_digest"],
            session_incarnation=play["observation"]["session_incarnation"],
            expected_revision=project["revision"], content_generation=project["content_generation"],
            idempotency_key="play",
        ))

        def picture(snapshot, x, y):
            params = dict(at_snapshot(snapshot), view={"width": 192, "height": 120, "x": 3, "y": -1},
                          pick={"x": x, "y": y})
            result = app.cli(snapshot["target"] + ".render", params)
            self.assertEqual(result["observation"], snapshot["observation"])
            self.assertEqual(result["origin"]["world_revision"], snapshot["revision"])
            self.assertEqual(result["pick"]["object_id"], snapshot["objects"][0]["object_id"])
            ppm = base64.b64decode(result["ppm_base64"], validate=True)
            self.assertEqual(hashlib.sha256(ppm).hexdigest(), result["sha256"])
            header = b"P6\n192 120\n255\n"
            self.assertTrue(ppm.startswith(header))
            self.assertEqual(len(ppm), len(header) + 192 * 120 * 3)
            return ppm[len(header):]

        def rgb(frame, x, y):
            offset = 3 * (y * 192 + x)
            return frame[offset:offset + 3].hex()

        world = picture(play, 48, 76)
        initial = picture(run, 48, 76)
        self.assertEqual(rgb(initial, 96, 76), "de7485")   # wall
        self.assertEqual(rgb(initial, 144, 44), "56e5b6")  # exit
        moved = app.cli("run.play", command(run, "go", actions=[1, -3]))
        after = picture(moved, 64, 60)
        self.assertEqual(rgb(after, 64, 60), "ffd05b")
        self.assertEqual(rgb(after, 96, 76), rgb(initial, 96, 76))
        self.assertEqual(picture(play, 48, 76), world)
        app.stop()

    def test_project_code_only_advances_the_authorized_run(self):
        app = gamecode.GameCode()
        app.setUp()
        self.addCleanup(app.doCleanups)
        app.start("local")
        app.cli("project.create", gamecode.CREATE)
        # Distinct behavior proves that the run executes the selected project.
        (app.source / "src" / "game.blood").write_text("""namespace game

pub fn advance(mut frame: Frame) {
    frame.x += 1
    frame.y += frame.action * 2
}

pub fn register() -> System {
    System { fixed_update: advance }
}
""")
        disk = app.cli("source.inspect", gamecode.PROJECT)
        code = app.cli("source.reconcile", dict(gamecode.PROJECT, disk_digest=disk["disk_digest"],
                       expected_revision=disk["project_revision"], idempotency_key="adopt"))
        args = app.build_args(code, "build")
        build = app.cli("code.build", args)
        app.cli("code.restart", app.restart_args(args, build))
        project = app.cli("session.snapshot", gamecode.SCENE)
        app.cli("edit.apply", dict(gamecode.SCENE, expected_revision=project["revision"],
                content_generation=project["content_generation"], idempotency_key="origin",
                commands=[{"op": "component.set", "object": {"object_id": "root"},
                           "type": "Transform", "field": "position", "value": [3.5, 2, 1]}]))
        project = app.cli("session.snapshot", gamecode.SCENE)
        play = app.cli("session.snapshot", PLAY)
        launch = dict(ipc.SCOPE, target="run", object_id="root", build_digest=build["build_digest"],
                      session_incarnation=play["observation"]["session_incarnation"],
                      expected_revision=project["revision"], content_generation=project["content_generation"],
                      idempotency_key="launch")
        app.cli("run.start_authored", launch, writer="agent", error="capability.denied")
        run = app.cli("run.start_authored", launch)
        self.assertEqual(run["player"]["position"], [3.5, 2, 1])
        read = {"target": "run", "world_id": run["world_id"]}
        batch = command(run, "batch", actions=[1, 2, -1])
        app.cli("run.play", batch, writer="a", error="capability.denied")
        app.cli("run.step", command(run, "skip"), error="run.mode")
        app.rpc("run.play", batch, drop=True)
        binary = app.source / ".ichor-game" / "builds" / build["build_digest"] / "game"
        moved = binary.rename(binary.with_suffix(".unavailable"))
        # Recovering a committed receipt cannot depend on running the program again.
        done = app.cli("run.play", batch)
        self.assertEqual(done["player"]["position"], [6.5, 6, 1])
        self.assertEqual(done["authored"]["frame"], {"tick": 3, "x": 3, "y": 4, "action": -1})
        self.assertEqual((done["observation"]["tick"], done["input_cursor"]), (3, 3))
        failed = command(done, "blocked", actions=[2])
        app.cli("run.play", failed, error="build.stale")
        moved.rename(binary)
        app.cli("run.play", failed, error="build.stale")
        self.assertEqual(app.cli("run.snapshot", read)["observation"], done["observation"])
        resumed = app.cli("run.play", command(done, "resume", actions=[2]))
        self.assertEqual(resumed["player"]["position"], [7.5, 10, 1])
        self.assertEqual(app.cli("session.snapshot", PLAY), play)
        self.assertEqual(app.cli("session.snapshot", gamecode.SCENE), project)
        app.source.rename(app.root / "original")
        app.source.mkdir()
        app.cli("run.play", command(resumed, "untrusted", actions=[1]), error="source.untrusted")
        close = command(resumed, "close")
        app.rpc("run.close", close, drop=True)
        self.assertTrue(app.cli("run.close", close)["closed"])
        app.cli("run.snapshot", read, error="run.closed")
        app.stop()


if __name__ == "__main__":
    unittest.main()
