"""Run SES-PREVIEW-023 with python3 tests/presets/check.py after building ichor and ichord."""

import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import select
import subprocess
import tempfile
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))
SCOPE = {"workspace_id": "w"}
PROJECT = {"project_id": "p-demo", "scene_id": "scene-main"}
FAST = dict(SCOPE, expected_revision=0, idempotency_key="cli:1", preset="fast_preview")
FINAL = dict(SCOPE, preset="final", target_id="ichor-cpu-v1")


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ichor-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.env = dict(os.environ, XDG_CONFIG_HOME=str(self.base / "config"), HOME=str(self.base))

    def start(self, name, project="main.json"):
        session = self.base / name
        process = subprocess.Popen(
            [BIN / "ichord", "--session", session, "--project", self.base / project],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env,
        )
        self.addCleanup(self.reap, process)
        self.assertTrue(select.select([process.stdout], [], [], 30)[0], "startup timeout")
        self.assertEqual(process.stdout.readline(), b"ready\n")
        return session, process

    @staticmethod
    def reap(process):
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=15)

    def invoke(self, server, method, params, writer="a"):
        session, _ = server
        call = subprocess.run(
            [BIN / "ichor", "--endpoint", session / f"{writer}.grant", "--json", method, json.dumps(params)],
            capture_output=True, timeout=30, stdin=subprocess.DEVNULL, env=self.env,
        )
        doc = json.loads(call.stdout)
        self.assertEqual((doc["operation"], doc["id"], doc["jsonrpc"]), (method, 1, "2.0"))
        return call.returncode, doc

    def cli(self, server, method, params, *, writer="a", error=None):
        code, doc = self.invoke(server, method, params, writer)
        if error:
            self.assertNotEqual(code, 0)
            self.assertNotIn("result", doc)
            self.assertEqual(doc["error"]["data"]["code"], error)
            return doc["error"]["data"]["details"]
        self.assertEqual(code, 0, doc.get("error"))
        return doc["result"]

    def stop(self, server):
        self.assertIs(self.cli(server, "server.stop", {}, writer="owner"), True)
        self.assertEqual(server[1].wait(timeout=15), 0)

    def test_default_workspace_follows_database_across_moves_and_isolates_namesakes(self):
        first = self.start("one")
        second = self.start("two", "other.json")
        default = dict(workspace_id=PROJECT["project_id"])
        saved = self.cli(first, "presentation.workspace.set", dict(FAST, **default))
        self.assertEqual(saved["preference_revision"], 1)
        untouched = self.cli(second, "presentation.inspect", default)
        self.assertEqual((untouched["preference_revision"], untouched["requested"]["preset"]), (0, "balanced"))
        self.assertEqual(self.cli(second, "presentation.preview", default)["source"], "default")

        # The editor uses the opaque discovery scope for scene pins and layout.
        def scope(server, writer="a"):
            return self.cli(server, "control.discover", {"ids": ["scene.list"]}, writer=writer).get("workspace_scope")

        key = scope(first)
        self.assertTrue(key)
        self.assertNotEqual(key, scope(second))
        self.assertNotEqual(key, scope(first, "b"))
        self.assertIsNone(scope(first, "viewer"))
        self.assertIsNone(scope(first, "agent"))
        self.stop(first)
        self.stop(second)
        (self.base / "main.json").rename(self.base / "moved.json")
        moved = self.start("three", "moved.json")
        self.assertEqual(scope(moved), key)
        self.assertEqual(self.cli(moved, "presentation.inspect", default), saved)
        self.stop(moved)

    def test_workspace_restart_and_one_off(self):
        first = self.start("first")
        methods = ["presentation.inspect", "presentation.workspace.set", "presentation.preview",
                   "presentation.cancel", "presentation.present"]
        discovered = self.cli(first, "control.discover", {"ids": methods})
        self.assertCountEqual([entry["id"] for entry in discovered["entries"]], methods)
        history = dict(PROJECT, after_sequence=0)
        events = self.cli(first, "transaction.list", history)
        project = (self.base / "main.json").read_bytes()
        initial = self.cli(first, "presentation.inspect", SCOPE)
        self.assertIsNone(initial["saved"])
        self.assertIsNone(initial["active"])
        self.assertEqual(initial["requested"]["preset"], "balanced")
        self.assertEqual(initial["source"], "default")
        self.assertEqual(initial["preference_revision"], 0)
        other = self.cli(first, "presentation.inspect", SCOPE, writer="b")
        self.assertEqual(other, initial)
        self.cli(first, "presentation.inspect", SCOPE, writer="viewer", error="capability.denied")
        reference = self.cli(first, "presentation.preview", FINAL)["active"]
        self.assertEqual(reference["mode"], "offscreen")
        self.assertTrue(reference["recipe_digest"])
        self.assertEqual(reference["recipe_revision"], 1)
        self.assertEqual(self.cli(first, "presentation.inspect", SCOPE, writer="owner"), initial)
        saved = self.cli(first, "presentation.workspace.set", FAST)
        self.assertEqual(saved["preference_revision"], 1)
        self.assertEqual(saved["source"], "workspace")
        self.assertEqual(saved["saved"]["preset"], "fast_preview")
        stale = dict(FAST, preset="balanced")
        conflict = self.cli(first, "presentation.workspace.set", stale, writer="owner", error="conflict.stale_revision")
        self.assertEqual((conflict["expected"], conflict["current"]), (0, 1))
        self.stop(first)

        second = self.start("second")
        self.assertEqual(self.cli(second, "presentation.inspect", SCOPE, writer="owner"), saved)
        reopened = self.cli(second, "presentation.preview", SCOPE)
        self.assertEqual((reopened["source"], reopened["requested"]["preset"], reopened["active"]["aa"]),
                         ("workspace", "fast_preview", "native"))
        self.cli(second, "presentation.workspace.set", FAST, writer="owner", error="conflict.stale_revision")
        self.assertEqual(self.cli(second, "presentation.workspace.set", FAST), saved)
        once = self.cli(second, "presentation.preview", dict(FINAL, include_pixels=True))
        self.assertEqual(once["source"], "invocation")
        self.assertEqual(once["saved"], saved["saved"])
        self.assertEqual(once["preference_revision"], 1)
        rgba = base64.b64decode(once["active"].pop("rgba_base64"), validate=True)
        self.assertEqual(len(rgba), 320 * 180 * 4)
        self.assertEqual(once["active"], reference)
        self.assertEqual(self.cli(second, "presentation.inspect", SCOPE), saved)
        self.assertEqual(self.cli(second, "presentation.preview", SCOPE), reopened)
        for source, field, value in [("session", "shadow_px", 512), ("view", "aa", reference["aa"])]:
            params = {**FINAL, f"{source}_{field}": value}
            issue = self.cli(second, "presentation.preview", params, error="presentation.override_conflict")
            self.assertEqual((issue["field"], issue["source"]), (field, source))
            self.assertEqual(self.cli(second, "presentation.inspect", SCOPE), saved)
        pending = self.cli(second, "presentation.preview", dict(FINAL, pending=True))
        self.assertIsNone(pending["active"])
        complete = dict(SCOPE, run_id=pending["pending"])
        self.assertEqual(self.cli(second, "presentation.cancel", complete), saved)
        self.cli(second, "presentation.present", complete, error="presentation.run_missing")
        self.assertEqual(self.cli(second, "presentation.inspect", SCOPE, writer="b"), other)
        self.assertEqual(self.cli(second, "transaction.list", history), events)
        self.assertEqual((self.base / "main.json").read_bytes(), project)
        self.stop(second)

    def test_invalid_prop_position_leaves_the_scene_and_frame_unchanged(self):
        server = self.start("limits")
        scope = dict(PROJECT, target="project")
        edit = dict(scope, content_generation="cg-1", expected_revision=0, idempotency_key="far")
        create = [dict(op="entity.create", parent={"object_id": "root"}, temp_id="far", name="Far"),
                  dict(op="component.add", object={"temp_id": "far"}, type="Transform",
                       value={"position": [1_000_000_000, -1_000_000_000, 0]})]
        made = self.cli(server, "edit.apply", dict(edit, commands=create))
        before = self.cli(server, "session.snapshot", scope)
        view = dict(SCOPE, preset="fast_preview", include_pixels=True)
        frame = self.cli(server, "presentation.preview", view)["active"]
        pixels = base64.b64decode(frame["rgba_base64"], validate=True)
        center = 4 * ((frame["height"] // 2) * frame["width"] + frame["width"] // 2)
        self.assertEqual(pixels[center:center + 4], bytes.fromhex("70c4ffff"))
        invalid = [dict(op="entity.rename", object={"object_id": "root"}, name="Unexpected"),
                   dict(op="component.set", object={"object_id": made["allocated"]["far"]},
                        type="Transform", field="position", value=[1_000_000_001, 0, 0])]
        failure = self.cli(server, "edit.apply", dict(edit, commands=invalid, expected_revision=1,
                           idempotency_key="invalid"), error="validation.failed")
        issue = failure["diagnostics"][0]
        self.assertEqual((issue["index"], issue["code"]), (1, "type.range"))
        self.assertEqual(self.cli(server, "session.snapshot", scope), before)
        self.assertEqual(self.cli(server, "presentation.preview", view)["active"], frame)
        self.stop(server)

    def test_imported_texture_uses_object_and_camera_transforms(self):
        server = self.start("art")
        project = {"project_id": PROJECT["project_id"]}
        source = {"asset_id": "paint", "path": "paint.ppm", "kind": "texture",
                  "bytes": list(b"P3 1 1 255 8 75 32"),
                  "origin": {"license": "CC0", "notice": "Swatch", "distribute": True}}
        self.cli(server, "asset.import", dict(project, expected_revision=0, source=source))
        ticket = self.cli(server, "content.prepare", dict(project, expected_revision=1), writer="owner")
        pin = self.cli(server, "content.publish", dict(project, attempt=ticket["attempt"]), writer="owner")
        root = {"object_id": "root"}
        edit = dict(PROJECT, target="project", expected_revision=0, idempotency_key="place",
                    content_generation=pin["content_generation"], commands=[
                        {"op": "asset.reference", "object": root, "type": "texture", "asset_id": "paint"},
                        {"op": "component.set", "object": root, "type": "Transform",
                         "field": "position", "value": [2, -1, 0]},
                        {"op": "component.set", "object": root, "type": "Transform",
                         "field": "scale", "value": [2, 1, 1]},
                        {"op": "component.set", "object": root, "type": "Transform",
                         "field": "rotation", "value": [0, 0, 90]},
                    ])
        changed = self.cli(server, "edit.apply", edit)
        self.cli(server, "presentation.preview", dict(SCOPE, camera={"zoom": 0}), error="validation.failed")
        view = dict(SCOPE, include_pixels=True, pending=True, camera={"x": 1, "zoom": 16})
        queued = self.cli(server, "presentation.preview", view)
        self.assertIsNone(queued["active"])
        result = self.cli(server, "presentation.present", dict(SCOPE, run_id=queued["pending"]))
        frame = result["active"]
        self.assertEqual(frame["revision"], changed["revision"])
        self.assertEqual(frame["content_generation"], pin["content_generation"])
        pixels = base64.b64decode(frame["rgba_base64"], validate=True)

        def pixel(x, y):
            offset = 4 * (y * frame["width"] + x)
            return pixels[offset:offset + 4]

        # (2, -1) relative to (1, 0) places the rotated 16 × 32 swatch at (176, 74).
        swatch = bytes([8, 75, 32, 255])
        self.assertEqual(pixel(176, 74), swatch)
        self.assertEqual(pixel(176, 86), swatch)
        self.assertNotEqual(pixel(188, 74), swatch)
        self.assertNotEqual(pixel(160, 90), swatch)
        self.stop(server)

    def test_concurrent_backends_accept_one_revision(self):
        servers = [self.start("s0"), self.start("s1", "other.json")]

        # The backends share personal settings and hold separate project locks.
        params = [FAST, dict(FAST, preset="balanced")]
        writers = ["owner", "a"]

        def attempt(i):
            return self.invoke(servers[i], "presentation.workspace.set", params[i], writers[i])

        with ThreadPoolExecutor(max_workers=2) as workers:
            replies = list(workers.map(attempt, range(2)))
        codes = [code for code, _ in replies]
        self.assertCountEqual(codes, [0, 3])
        self.assertEqual(replies[codes.index(3)][1]["error"]["data"]["code"], "conflict.stale_revision")
        saved = replies[codes.index(0)][1]["result"]
        self.assertEqual(saved["preference_revision"], 1)
        winner = codes.index(0)
        self.assertEqual(self.cli(servers[winner], "presentation.workspace.set", params[winner], writer=writers[winner]), saved)
        for server in servers:
            self.assertEqual(self.cli(server, "presentation.inspect", SCOPE), saved)
            self.stop(server)


if __name__ == "__main__":
    unittest.main()
