"""Fixture for the retained live LLDB control. See PROGRESS/native-parity.md."""

import hashlib
import json
import os
from pathlib import Path
import select
import socket
import struct
import subprocess
import tempfile
import unittest


BUILD = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build")).resolve()
PROJECT = {"project_id": "p-demo"}
CREATE = {**PROJECT, "idempotency_key": "create"}
SCENE = {**PROJECT, "scene_id": "scene-main", "target": "project"}
FRAME = {"tick": 9, "x": 3, "y": 5, "action": -2}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def receive(stream, size):
    data = bytearray()
    while len(data) < size:
        chunk = stream.recv(size - len(data))
        if not chunk:
            raise EOFError("truncated reply")
        data.extend(chunk)
    return data


class GameCode(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="ichor-code-", dir="/tmp")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "local game"

    def start(self, name, trusted=True, exports=None):
        self.session = self.root / name
        args = [BUILD / "ichord", "--session", self.session, "--project", self.root / "project.db"]
        if trusted:
            args.extend(["--trusted-source", self.source])
        if exports is not None:
            args.extend(["--export-root", exports])
        self.server = subprocess.Popen(args, cwd=self.root, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 30)[0], "startup timeout")
        self.assertEqual(self.server.stdout.readline(), b"ready\n")

    def reap(self, child):
        if child.poll() is None:
            child.kill()
        child.communicate(timeout=10)

    def stop(self):
        self.assertIs(self.cli("server.stop", {}), True)
        self.assertEqual(self.server.wait(timeout=10), 0)

    def cli(self, method, params, *, writer="owner", error=None):
        grant = self.session / f"{writer}.grant"
        proc = subprocess.run([BUILD / "ichor", "--endpoint", grant, "--json", method,
                               json.dumps(params)], cwd=self.root, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=180)
        doc = json.loads(proc.stdout)
        self.assertEqual((doc["operation"], doc["jsonrpc"], doc["id"]), (method, "2.0", 1))
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn("result", doc)
            self.assertEqual(doc["error"]["data"]["code"], error, method)
            return doc["error"]["data"].get("details")
        self.assertEqual(proc.returncode, 0, (method, doc.get("error")))
        return doc["result"]

    def rpc(self, method, params, *, drop=False):
        # Only the grant from this test's own disposable session is used.
        grant = (self.session / "owner.grant").read_bytes()
        body = json.dumps({"jsonrpc": "2.0", "id": 81, "method": method, "params": params}).encode()
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as stream:
            stream.settimeout(180)
            stream.connect(str(self.session / "rpc.sock"))
            stream.sendall(grant + struct.pack(">I", len(body)) + body)
            size, = struct.unpack(">I", receive(stream, 4))
            self.assertTrue(0 < size <= 16_777_216)
            if drop:
                return
            reply = json.loads(receive(stream, size))
        self.assertEqual((reply["id"], reply["jsonrpc"]), (81, "2.0"))
        self.assertNotIn("error", reply)
        return reply["result"]

    def build_args(self, project, key, profile="development"):
        generation = self.cli("session.snapshot", SCENE)["content_generation"]
        return {**PROJECT, "source_digest": project["source_digest"], "profile": profile,
                "content_generation": generation, "expected_revision": project["project_revision"],
                "idempotency_key": key}

    def compile(self, args):
        candidate = self.cli("code.build", args)
        self.assertEqual(candidate, self.rpc("code.status", PROJECT)["candidate"])
        for field in ["source_digest", "content_generation", "profile"]:
            self.assertEqual(candidate[field], args[field])
        self.assertTrue(candidate["toolchain"].startswith("blood 0.0.19 "))
        self.assertRegex(candidate["toolchain_digest"], r"^[0-9a-f]{64}$")
        code = self.source / ".ichor-game"
        digest = candidate["build_digest"]
        self.assertEqual(sha256(code / "builds" / digest / "game"), digest)
        self.assertEqual(sha256(code / (args["source_digest"] + ".json")), args["source_digest"])
        descriptor = json.dumps(candidate["descriptor"], separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(descriptor).hexdigest(), candidate["catalog_digest"])
        return candidate

    def restart_args(self, args, candidate):
        return {**PROJECT, "expected_revision": args["expected_revision"],
                "content_generation": args["content_generation"], "build_digest": candidate["build_digest"],
                "idempotency_key": "restart-" + args["idempotency_key"]}
