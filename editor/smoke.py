"""Exercise a disposable service, two real clients and the native offscreen host."""

import argparse
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import tempfile


def smoke(server, cli, screenshot):
    with tempfile.TemporaryDirectory(prefix="ichor-ui-", dir="/tmp") as work:
        root = Path(work)
        session = root / "run"
        process = subprocess.Popen(
            [server, "--session", session, "--project", root / "test.project"],
            stdout=subprocess.PIPE,
        )

        def call(writer, method, params):
            result = subprocess.check_output(
                [cli, "--endpoint", session / f"{writer}.grant", "--json",
                 method, json.dumps(params)],
                timeout=30,
            )
            return json.loads(result)["result"]

        try:
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                if not selector.select(timeout=20) or process.stdout.readline() != b"ready\n":
                    raise RuntimeError("Local test session did not start")
            scope = {"project_id": "p-demo", "scene_id": "scene-main"}
            call("b", "edit.apply", {
                **scope, "target": "project", "expected_revision": 0,
                "content_generation": "cg-1", "idempotency_key": "cli-initial",
                "commands": [{"op": "component.set", "object": {"object_id": "root"},
                              "type": "Transform", "field": "position", "value": [2, 0, 0]}],
            })
            env = dict(os.environ, ICHOR_EDITOR_SMOKE=work, BLOOD_NO_VERDICT_CACHE="1")
            result = subprocess.run(
                ["blood", "test", "editor/host_tests.blood", "--engine", "native", "--show-output"],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                timeout=900,
            )
            print(result.stdout, end="")
            result.check_returncode()
            if "Ichor editor native offscreen and IPC passed" not in result.stdout:
                raise RuntimeError("Missing native-host evidence")
            scene = call("b", "session.snapshot", scope)
            if scene["revision"] != 2 or scene["objects"][0]["position"] != [8, 0, 0]:
                raise RuntimeError("CLI and editor snapshots disagree")
            if screenshot:
                shutil.copyfile(root / "editor.png", screenshot)
            call("owner", "server.stop", {})
            if process.wait(timeout=10):
                raise RuntimeError("Session shutdown failed")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("cli", type=Path)
    parser.add_argument("--screenshot", type=Path)
    options = parser.parse_args()
    smoke(options.server.resolve(), options.cli.resolve(), options.screenshot)
