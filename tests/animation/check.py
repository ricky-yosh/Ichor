"""Import, publish, attach, sample and render a two-cell beacon using the real CLI."""

import base64
import hashlib
import json
import os
from pathlib import Path
import select
import subprocess
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
BIN = Path(os.environ.get("ICHOR_BIN_DIR", HERE.parents[1] / "build")).resolve()
PROJECT = {"project_id": "p-demo"}
SCENE = dict(PROJECT, scene_id="scene-main")


class Animation(unittest.TestCase):
    def call(self, method, params, *, writer="owner", error=""):
        command = [BIN / "ichor", "--endpoint", self.session / f"{writer}.grant",
                   "--json", method, json.dumps(params, separators=(",", ":"))]
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        reply = json.loads(result.stdout)
        self.assertEqual(reply["operation"], method)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(reply["error"]["data"]["code"], error)
            return
        self.assertEqual(result.returncode, 0, reply.get("error"))
        return reply["result"]

    def render(self, cursor, y, expected):
        picture = self.call("run.render", dict(cursor, view={"width": 64, "height": 64, "zoom": 8},
                                               pick={"x": 32, "y": y}))
        self.assertEqual(picture["pick"]["source_id"], "root")
        image = base64.b64decode(picture["ppm_base64"], validate=True)
        self.assertEqual(hashlib.sha256(image).hexdigest(), picture["sha256"])
        header = b"P6\n64 64\n255\n"
        self.assertTrue(image.startswith(header))
        at = len(header) + (64 * y + 32) * 3
        self.assertEqual(image[at:at + 3], expected)
        return picture["origin"]["publication"]

    def test_beacon(self):
        folder = tempfile.TemporaryDirectory(prefix="anim-", dir="/tmp")
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        self.session = root / "session"
        server = subprocess.Popen([BIN / "ichord", "--session", self.session, "--project", root / "scene.db"],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(server.communicate, timeout=10)
        self.addCleanup(server.kill)
        self.assertTrue(select.select([server.stdout], [], [], 30)[0], "server startup timeout")
        self.assertEqual(server.stdout.readline(), b"ready\n")
        assets = [("atlas", "texture", b"P3 2 1 255 255 0 0 0 255 0"),
                  ("beacon", "animation", (HERE / "beacon.json").read_bytes())]
        for revision, (name, kind, data) in enumerate(assets):
            source = {"asset_id": name, "kind": kind, "path": f"art/{name}", "bytes": list(data),
                      "origin": {"license": "CC0", "notice": "Animation fixture", "distribute": True}}
            self.call("asset.import", dict(PROJECT, expected_revision=revision, source=source,
                                            idempotency_key=name))
        ticket = self.call("content.prepare", dict(PROJECT, expected_revision=2, idempotency_key="cook"))
        generation = self.call("content.publish", dict(PROJECT, attempt=ticket["attempt"],
                                                        idempotency_key="publish"))["content_generation"]
        actor, controller = {"object_id": "root"}, {"temp_id": "controller"}
        commands = [
            dict(op="asset.reference", object=actor, type="texture", asset_id="atlas"),
            dict(op="entity.create", parent=actor, temp_id="controller", name="Beacon"),
            dict(op="asset.reference", object=controller, type="animation", asset_id="beacon"),
            dict(op="component.add", object=controller, type="Reference", value={"target": actor}),
        ]
        edit = self.call("edit.apply", dict(SCENE, target="project", expected_revision=0, commands=commands,
                                            content_generation=generation, idempotency_key="attach"))
        before = self.call("session.snapshot", SCENE)
        pin = dict(PROJECT, expected_revision=edit["revision"], content_generation=generation)
        query = dict(pin, asset_id="beacon", tick=12)
        sample = self.call("animation.sample", query)
        self.assertEqual(sample["pose"]["world"][0]["translation"]["y"], -2)
        self.assertEqual(sample["events"], [{"tick": 12, "name": "flash"}])
        self.assertEqual(self.call("animation.sample", dict(query, alpha=0.5))["pose"]["sprite"], 0)
        self.assertEqual(self.call("animation.sample", query), sample)
        self.call("animation.sample", query, writer="viewer", error="capability.denied")
        self.assertEqual(self.call("session.snapshot", SCENE), before)

        session = self.call("session.info", {})
        run = self.call("run.start", dict(pin, scene_id="scene-main", target="run",
                                         session_incarnation=session["session_incarnation"], idempotency_key="play"))
        cursor = dict(target="run", world_id=run["world_id"], expected_revision=run["revision"],
                      expected_observation=run["observation"], content_generation=generation)
        assets = self.render(cursor, 32, bytes([255, 0, 0]))
        self.assertIn(sample["product_hash"], [item["product_hash"] for item in assets["assets"]])
        for tick in range(1, 13):
            run = self.call("run.step", dict(cursor, idempotency_key=f"step-{tick}"))
            cursor.update(expected_revision=run["revision"], expected_observation=run["observation"])
        self.assertEqual(run["tick"], 12)
        self.assertEqual(self.render(cursor, 16, bytes([0, 255, 0])), assets)
        self.call("asset.revoke", dict(PROJECT, expected_revision=2, asset_id="beacon", idempotency_key="revoke"))
        self.call("animation.sample", query, error="asset.rights")
        self.call("run.render", dict(cursor, view={"width": 64, "height": 64}), error="asset.rights")
        self.call("run.close", dict(cursor, idempotency_key="close"))
        self.call("server.stop", {})
        self.assertEqual(server.wait(timeout=15), 0)


if __name__ == "__main__":
    unittest.main()
