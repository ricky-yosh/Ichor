"""Run the installed Rune player offscreen. Pass shooter for the 3D scene fixture."""

import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests/export"))
from check import LocalDelivery, PROJECT, SCENE


def smoke(template="starter"):
    fixture = LocalDelivery()
    fixture.setUp()
    try:
        fixture.start("builder")
        create = {**PROJECT, "idempotency_key": "create"}
        if template == "shooter":
            create["template"] = template
        project = fixture.rpc("project.create", create)
        paint = {"asset_id": "paint", "path": "paint.ppm", "kind": "texture",
                 "bytes": list(b"P3 1 1 255 8 75 32"),
                 "origin": {"license": "CC0", "notice": "Player swatch", "distribute": True}}
        fixture.rpc("asset.import", {**PROJECT, "expected_revision": 0, "source": paint})
        request = fixture.build(project, "key", "player")
        if template == "starter":
            changed = fixture.rpc("edit.apply", {
                **SCENE, "expected_revision": request["revision"], "idempotency_key": "paint",
                "content_generation": request["content_generation"],
                "commands": [{"op": "asset.reference", "object": {"object_id": "root"},
                              "type": "texture", "asset_id": "paint"}],
            })
            request["revision"] = changed["revision"]
        digest = fixture.publish(fixture.prepare(request))
        fixture.rpc("server.stop", {})
        fixture.assertEqual(fixture.server.wait(timeout=10), 0)
        fixture.source.rename(fixture.base / "offline")
        fixture.installer("install", fixture.home, fixture.packages / digest, digest)
        env = dict(os.environ, ICHOR_PLAYER_SMOKE=str(fixture.home), ICHOR_PLAYER_HASH=digest,
                   ICHOR_PLAYER_TEMPLATE=template, BLOOD_NO_VERDICT_CACHE="1")
        run = subprocess.run(["blood", "test", "--engine", "native", "--show-output",
                              "player/host_tests.blood"], cwd=ROOT, env=env, timeout=240,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(run.stdout, end="")
        if run.returncode or "Installed player offscreen smoke passed" not in run.stdout:
            raise SystemExit("The offscreen player did not complete its installed-game check.")
    finally:
        fixture.doCleanups()


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["starter"], ["shooter"]):
        raise SystemExit("python3 tests/player/smoke.py [starter|shooter]")
    smoke(*sys.argv[1:])
