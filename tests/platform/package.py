"""Extend the real delivery integration fixture. No new installer or export path."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "export"))
import check as delivery


class Platform(delivery.LocalDelivery):
    def record(self, event, **data):
        with (OUT / "delivery.jsonl").open("a") as stream:
            print(json.dumps({"event": event, **data}), file=stream)

    def rpc(self, method, params, **options):
        reply = super().rpc(method, params, **options)
        self.record("rpc", method=method, params=params, result=reply, **options)
        return reply

    def installer(self, *args, **options):
        reply = super().installer(*args, **options)
        self.record("installer", args=list(map(str, args)), result=reply, **options)
        return reply

    def published(self):
        return sorted(p.name for p in self.packages.iterdir()) if self.packages.exists() else []

    def test_missing_requirements(self):
        # Fail startup after binding the local socket, then reopen this project
        # path and session to exercise both the listener and file-lock unwind.
        project = self.base / "project.json"
        project.write_bytes(b"invalid database")
        session = self.base / "missing"
        bad = subprocess.run([delivery.BUILD / "ichord", "--session", session, "--project", project],
                             stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
        self.assertEqual(bad.returncode, 4, bad.stderr)
        unwound = not session.exists()
        self.assertTrue(unwound)
        project.rename(self.base / "invalid")
        # Finder can also find the official compiler under $HOME.
        empty = self.base / "no-compiler"
        empty.mkdir()
        with patch.dict(os.environ, PATH=str(empty), HOME=str(empty)):
            self.start("missing")
        self.record("unwind", exit=bad.returncode, removed=unwound, reopened=session.is_dir())
        p = delivery.PROJECT
        source = self.rpc("project.create", {**p, "idempotency_key": "create"})
        scene = self.rpc("session.snapshot", delivery.SCENE)
        build = {**p, "profile": "release", "content_generation": scene["content_generation"]}
        for error in ("build.toolchain", "build.incompatible"):
            if error == "build.incompatible":
                module = self.source / "module.json"
                module.write_text(json.dumps({**json.loads(module.read_text()), "capability": "missing.device"}))
                inspection = self.rpc("source.inspect", p)
                source = self.rpc("source.reconcile", {**p, "expected_revision": source["project_revision"],
                                  "disk_digest": inspection["disk_digest"], "idempotency_key": "reconcile"})
            self.rpc("code.build", {**build, "expected_revision": source["project_revision"],
                     "source_digest": source["source_digest"], "idempotency_key": error}, status=1, error=error)
            status = self.rpc("code.status", p)
            self.record("build-refused", error=error, published=self.published())
            self.assertIsNone(status["active"])
            self.assertIsNone(status["candidate"])
            self.assertEqual(self.published(), [])
        self.rpc("export.prepare", {**p, "revision": scene["revision"], "content_generation": scene["content_generation"],
                 "build_digest": "0" * 64, "project_snapshot": "0" * 64, "roots": ["scene-main"],
                 "current_only": True, "idempotency_key": "no-build"}, status=1, error="export.build")
        self.record("no-publication", published=self.published())
        self.assertEqual(self.published(), [])
        self.assertIs(self.rpc("server.stop", {}), True)
        code = self.server.wait(timeout=10)
        self.record("server-stop", exit=code, removed=not session.exists())
        self.assertEqual(code, 0)
        self.assertFalse(session.exists())

    def build(self, project, key, name):
        inputs = super().build(project, key, name)
        if name == "a":
            self.first = project, inputs
        return inputs

    def prepare(self, inputs):
        job = super().prepare(inputs)
        if inputs["idempotency_key"] in ("a", "repeat", "b"):
            stages = list(self.packages.glob(".stage-*"))
            self.assertEqual(len(stages), 1)
            shutil.copytree(stages[0], OUT / inputs["idempotency_key"], symlinks=True)
        return job

    def publish(self, job):
        first = super().publish(job)
        if hasattr(self, "first"):
            # A new key forces a fresh compiler invocation. Keep both
            # independent stages before publication can deduplicate them.
            project, inputs = self.first
            del self.first
            code = {**delivery.PROJECT, "content_generation": inputs["content_generation"],
                    "expected_revision": project["project_revision"]}
            binary = self.rpc("code.build", {**code, "profile": "release", "source_digest": project["source_digest"],
                              "idempotency_key": "build-repeat"})
            self.rpc("code.restart", {**code, "build_digest": binary["build_digest"],
                     "idempotency_key": "restart-repeat"})
            repeat = {**inputs, "build_digest": binary["build_digest"], "idempotency_key": "repeat"}
            self.assertEqual(first, super().publish(self.prepare(repeat)))
        return first

    def launch(self, installed, x):
        super().launch(installed, x)
        path = Path(installed["path"])
        self.assertEqual(path, self.home / "releases" / installed["package_hash"])
        frame = {"tick": 0, "x": 0, "y": 0, "action": 1}
        for action in (1, -1, 3):
            frame["action"] = action
            child = subprocess.run([path / "game", json.dumps(frame)], cwd=path,
                                   stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=10)
            observed = json.loads(child.stdout)
            # Both starter builds move vertically for action 3. Only the
            # horizontal multiplier changes between release A and B.
            self.assertEqual(observed, {**frame, "tick": frame["tick"] + 1,
                                        "x": frame["x"] + (0 if action == 3 else x * action),
                                        "y": frame["y"] + int(action == 3)})
            self.record("tick", package=installed["package_hash"], before=frame, after=observed)
            frame = observed
        refused = subprocess.run([path / "game", '{"method":"debug.enable"}'], cwd=path,
                                 stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
        self.assertEqual((refused.returncode, refused.stdout), (2, b""))
        self.record("rejected-debug", package=installed["package_hash"], exit=refused.returncode)


if __name__ == "__main__":
    delivery.BUILD = Path(sys.argv[1]).resolve()
    OUT = Path(sys.argv[2]).resolve()
    OUT.mkdir(mode=0o700)
    unittest.main(argv=[sys.argv[0]], verbosity=2)
