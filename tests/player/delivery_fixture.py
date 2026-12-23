"""Fixture for the retained installed Rune player. See PROGRESS/native-parity.md."""

import base64
import hashlib
import json
from pathlib import Path
import select
import subprocess
import tempfile
import unittest


BUILD = Path(__file__).resolve().parents[2] / "build"
PROJECT = {"project_id": "p-demo"}
SCENE = {**PROJECT, "scene_id": "scene-main", "target": "project"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LocalDelivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ichor-export-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.source = self.base / "source"
        self.packages = self.base / "packages"
        self.home = self.base / "player"

    def start(self, name):
        self.session = self.base / name
        self.server = subprocess.Popen([
            BUILD / "ichord", "--session", self.session, "--project", self.base / "project.json",
            "--trusted-source", self.source, "--export-root", self.packages,
        ], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 20)[0], "startup timeout")
        if self.server.stdout.readline() != b"ready\n":
            self.fail(f"server exited before startup with status {self.server.wait(timeout=10)}")

    def reap(self, child):
        if child.poll() is None:
            child.kill()
        child.communicate(timeout=10)

    def rpc(self, method, params, *, status=0, error=None, writer="owner"):
        result = subprocess.run([
            BUILD / "ichor", "--endpoint", self.session / f"{writer}.grant",
            "--json", method, json.dumps(params),
        ], stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
        self.assertEqual(result.returncode, status, f"{method} {result.stdout[:500]}")
        doc = json.loads(result.stdout)
        self.assertEqual((doc["operation"], doc["jsonrpc"], doc["id"]), (method, "2.0", 1))
        if error:
            self.assertEqual(doc["error"]["data"]["code"], error)
            self.assertNotIn("result", doc)
            return
        return doc["result"]

    def installer(self, *args, error=None):
        result = subprocess.run([BUILD / "ichor-install", *args], stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 1 if error else 0, result.stderr)
        if error:
            failure = json.loads(result.stderr)
            self.assertEqual(failure["code"], error)
            self.assertFalse(result.stdout)
            return failure
        return json.loads(result.stdout)

    def build(self, project, key, name):
        doc = {"format": "scene", "version": 2, "objects": [{"object_id": key}]}
        source = {"asset_id": "scene-main", "kind": "scene", "path": "main.scene",
                  "bytes": list(json.dumps(doc).encode()),
                  "origin": {"license": "CC0", "notice": f"Fixture {key}", "distribute": True}}
        revision = self.rpc("content.pin", PROJECT)["revision"]
        self.rpc("asset.import", {**PROJECT, "source": source, "expected_revision": revision})
        attempt = self.rpc("content.prepare", {**PROJECT, "expected_revision": revision + 1, "clean": True})
        pin = self.rpc("content.publish", {**PROJECT, "attempt": attempt["attempt"]})
        code = {**PROJECT, "expected_revision": project["project_revision"],
                "content_generation": pin["content_generation"]}
        build = self.rpc("code.build", {**code, "profile": "release", "source_digest": project["source_digest"],
                                        "idempotency_key": f"build-{name}"})
        self.rpc("code.restart", {**code, "build_digest": build["build_digest"],
                                  "idempotency_key": f"restart-{name}"})
        scene = self.rpc("session.snapshot", SCENE)
        self.assertEqual(scene["content_generation"], pin["content_generation"])
        return {**PROJECT, "revision": scene["revision"], "build_digest": build["build_digest"],
                "content_generation": pin["content_generation"], "project_snapshot": pin["project_snapshot"],
                "roots": ["scene-main", "paint"], "current_only": True, "idempotency_key": name}

    def prepare(self, inputs):
        running = self.rpc("export.prepare", inputs)
        self.assertEqual((running["status"], running["package_hash"]), ("running", ""))
        return {"job_id": running["job_id"]}

    def publish(self, job):
        published = self.rpc("export.publish", job)
        self.assertEqual((published["status"], published["freshness"]), ("succeeded", "current"))
        digest = published["package_hash"]
        package = self.packages / digest
        manifest = package / "manifest.json"
        self.assertEqual(sha256(manifest), digest)
        self.assertEqual(json.loads(manifest.read_bytes()), published["manifest"])
        names = {"game", "NOTICE.txt", "scenes.json", "content.json"}
        self.assertEqual({p.name for p in package.iterdir()}, names | {"manifest.json"})
        self.assertEqual({e["name"] for e in published["manifest"]["entries"]}, names)
        for entry in published["manifest"]["entries"]:
            path = package / entry["name"]
            self.assertEqual((sha256(path), path.stat().st_size), (entry["hash"], entry["bytes"]))
        artifact = published["artifact"]
        self.assertEqual(artifact["hash"], "sha256:" + digest)
        download = self.rpc("artifact.get", {"artifact_id": artifact["id"], "expected_hash": artifact["hash"]})
        self.assertEqual(base64.b64decode(download["data_base64"], validate=True), manifest.read_bytes())
        self.assertEqual(self.installer("verify", package, digest), published["manifest"])
        return digest
