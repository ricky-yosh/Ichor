"""Drive one private Scene@2 comparison through the real server and CLI."""

import base64
import hashlib
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest


gamecode = SimpleNamespace(**runpy.run_path(str(Path(__file__).resolve().parents[1] / "gamecode" / "check.py")))


class GamePreview(unittest.TestCase):
    def test_interactive_draft(self):
        project = gamecode.GameCode()
        project.setUp()
        self.addCleanup(project.doCleanups)
        project.start("trial")
        call = project.cli
        created = call("project.create", dict(gamecode.CREATE, template="2d"))
        build_args = project.build_args(created, "build")
        built = call("code.build", build_args)
        call("code.restart", project.restart_args(build_args, built))

        initial = call("session.snapshot", gamecode.SCENE)
        edit = dict(gamecode.SCENE, expected_revision=initial["revision"],
                    content_generation=initial["content_generation"], commands=[
                        dict(op="entity.create", temp_id="lamp", parent={"object_id": "root"}, name="Lamp"),
                        dict(op="component.add", object={"temp_id": "lamp"}, type="Transform",
                             value={"position": [1, 0, 0]}),
                    ])
        plan = call("author.batch.plan", edit)
        start = dict(edit, commands=plan["commands"], digest=plan["digest"], idempotency_key="trial",
                     player_id="root", game_build=built["build_digest"])
        call("preview.start_game", start, writer="a", error="capability.denied")
        opened = call("preview.start_game", start)
        self.assertEqual((opened["mode"], opened["template"], opened["game_build"]),
                         ("game", "2d", built["build_digest"]))
        self.assertNotIn("execution", opened)
        self.assertEqual(call("preview.start_game", start), opened)
        trial = dict(trial_id=opened["trial_id"])
        call("preview.get", trial, writer="a", error="preview.missing")
        step = dict(trial, input="interact", tick=0)
        acted = call("preview.step", step)
        self.assertEqual(acted["execution"], {
            "plugin": "ichor.template.2d", "calls": 2,
            "lifecycle": ["Discover", "Load", "Register", "Validate", "Activate", "Run",
                          "Quiesce", "SafePoint", "Remove", "Deactivate", "Unload"],
        })
        call("preview.get", trial, writer="a", error="preview.missing")
        self.assertEqual(acted["base"]["event"], "")
        self.assertEqual(acted["candidate"]["event"], "interact")
        self.assertIn("Interacted with lamp", acted["candidate"]["game"]["hud"])
        call("preview.step", step, error="conflict.stale_observation")
        view = dict(trial, tick=1, digest=plan["digest"], side="candidate",
                    view=dict(width=96, height=72, zoom=16), pick=dict(x=64, y=36))
        draft = call("preview.render", view)
        self.assertEqual(draft["pick"], dict(kind="object", temp_id="lamp", object_id="", name="Lamp"))
        self.assertEqual(hashlib.sha256(base64.b64decode(draft["ppm_base64"])).hexdigest(), draft["sha256"])
        base = call("preview.render", dict(view, side="base"))
        self.assertIsNone(base["pick"])
        self.assertNotEqual(base["sha256"], draft["sha256"])
        self.assertEqual(call("session.snapshot", gamecode.SCENE), initial)

        # An unreconciled source edit invalidates the host pin even while the
        # previous executable is still active. Never rebuild in a trial.
        accept = dict(trial, digest=plan["digest"], idempotency_key="accept")
        source = project.source / "src" / "game.blood"
        original = source.read_bytes()
        source.write_bytes(original + b"\n")
        call("preview.step", dict(step, tick=1), error="build.stale")
        call("preview.render", view, error="build.stale")
        call("preview.accept", accept, error="build.stale")
        source.write_bytes(original)
        self.assertEqual(call("preview.get", trial), acted)
        kept = call("preview.accept", accept)
        updated = call("session.snapshot", gamecode.SCENE)
        self.assertEqual(updated["revision"], initial["revision"] + 1)
        self.assertEqual(updated["objects"][-1]["object_id"], kept["allocated"]["lamp"])
        project.stop()
        project.start("reopened")
        self.assertEqual(call("preview.accept", accept), kept)
        call("preview.get", trial, error="preview.closed")
        project.stop()


if __name__ == "__main__":
    unittest.main()
