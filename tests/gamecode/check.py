"""Exercise a trusted Blood game through the ordinary CLI and a second RPC client."""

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
METHODS = {"project.create", "source.inspect", "source.reconcile", "code.status",
           "code.build", "code.build.receipt", "code.restart", "code.restart.receipt", "code.run", "code.play"}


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

    def methods(self, writer):
        catalog = self.cli("control.discover", {"ids": sorted(METHODS)}, writer=writer)
        return {entry["id"] for entry in catalog["entries"]}

    def test_startup_trust_and_grants(self):
        self.start("disabled", trusted=False)
        self.assertEqual(self.methods("owner"), set())
        self.cli("project.create", CREATE, error="source.untrusted")
        self.assertFalse(self.source.exists())
        self.stop()

        self.start("trusted")
        self.assertEqual(self.methods("owner"), METHODS)
        for writer in ["a", "agent", "viewer"]:
            self.assertEqual(self.methods(writer), set())
            self.cli("project.create", CREATE, writer=writer, error="permission.denied")
        other = self.root / "other"
        for key in ["source", "source_root", "compiler"]:
            self.cli("project.create", {**CREATE, key: str(other)}, error="validation.failed")
        self.assertFalse(other.exists())
        self.assertFalse((self.source / "src").exists())
        manifest = self.source / "package.blood"
        manifest.write_text('Package { name: "existing" }')
        self.cli("project.create", CREATE, error="project.exists")
        self.assertEqual(manifest.read_text(), 'Package { name: "existing" }')
        self.assertFalse((self.source / "src").exists())
        self.source.rename(self.root / "original")
        other.mkdir()
        self.source.symlink_to(other, target_is_directory=True)
        self.cli("project.create", CREATE, error="source.untrusted")
        self.assertEqual(list(other.iterdir()), [])
        self.stop()

    def inspect(self):
        result = self.cli("source.inspect", PROJECT)
        self.assertEqual(result, self.rpc("source.inspect", PROJECT))
        return result

    def test_export_requires_original_source_directory(self):
        exports = self.root / "packages"
        exports.mkdir()
        self.start("delivery", exports=exports)
        self.cli("project.create", CREATE)
        self.source.rename(self.root / "original")
        self.source.mkdir()
        self.cli("code.status", PROJECT, error="source.untrusted")
        self.cli("export.prepare", dict(
            PROJECT, revision=0, content_generation="cg-1", project_snapshot="0" * 64,
            build_digest="0" * 64, roots=["scene-main"], current_only=True,
            idempotency_key="wrong-source",
        ), error="source.untrusted")
        self.assertFalse(list(exports.iterdir()))
        self.assertFalse(list(self.source.iterdir()))
        self.stop()

    def test_export_requires_original_destination_directory(self):
        exports = self.root / "packages"
        self.start("delivery", exports=exports)
        exports.rename(self.root / "original")
        exports.mkdir()
        self.cli("export.prepare", dict(
            PROJECT, revision=0, content_generation="cg-1", project_snapshot="0" * 64,
            build_digest="0" * 64, roots=["scene-main"], current_only=True,
            idempotency_key="wrong-destination",
        ), error="export.unavailable")
        self.assertFalse(list(exports.iterdir()))
        self.stop()

    def reconcile(self, key):
        disk = self.inspect()
        args = {**PROJECT, "disk_digest": disk["disk_digest"], "expected_revision": disk["project_revision"],
                "idempotency_key": key}
        self.rpc("source.reconcile", args, drop=True)
        project = self.cli("source.reconcile", args)
        self.assertEqual(project["source_digest"], disk["disk_digest"])
        self.assertEqual(project["project_revision"], disk["project_revision"] + 1)
        self.assertEqual(project, self.rpc("code.status", PROJECT))
        self.cli("source.reconcile", {**args, "idempotency_key": f"stale-{key}"}, error="conflict.stale_revision")
        return project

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

    def active(self, build, x):
        status = self.cli("code.status", PROJECT)
        self.assertEqual(status, self.rpc("code.status", PROJECT))
        self.assertEqual(status["active"], build)
        frame = {**PROJECT, "frame": FRAME, "build_digest": build["build_digest"]}
        self.assertEqual(self.cli("code.run", frame), {**FRAME, "tick": 10, "x": x})

    def publish_content(self):
        revision = self.cli("content.pin", PROJECT)["revision"]
        scene = {"format": "scene", "version": 2, "objects": [{"object_id": "room"}]}
        asset = {"asset_id": "scene-main", "kind": "scene", "path": "main.scene",
                 "bytes": list(json.dumps(scene).encode()),
                 "origin": {"license": "CC0", "notice": "Test room", "distribute": True}}
        self.cli("asset.import", {**PROJECT, "expected_revision": revision, "source": asset})
        ticket = self.cli("content.prepare", {**PROJECT, "expected_revision": revision + 1, "clean": True})
        self.cli("content.publish", {**PROJECT, "attempt": ticket["attempt"]})

    def test_build_reconcile_and_restart(self):
        self.start("first")
        self.rpc("project.create", CREATE, drop=True)
        project = self.cli("project.create", CREATE)
        self.assertEqual(project, self.rpc("code.status", PROJECT))
        self.assertIsNone(project["active"])
        self.assertIsNone(project["candidate"])
        self.assertEqual(project["project_revision"], 1)
        self.assertEqual(project["source_digest"], self.inspect()["disk_digest"])
        self.assertIn('toolchain: "0.0.19"', (self.source / "package.blood").read_text())
        direct = subprocess.run(["blood", "run"], cwd=self.source, stdin=subprocess.DEVNULL,
                                capture_output=True, check=True, timeout=180)
        self.assertEqual(json.loads(direct.stdout), {"tick": 1, "x": 1, "y": 0, "action": 1})

        for filename in ["package.blood", "src/entry.blood"]:
            path = self.source / filename
            generated = path.read_text()
            path.write_text(generated + "\n// unexpected override\n")
            changed = self.inspect()
            self.assertNotEqual(changed["disk_digest"], project["source_digest"])
            self.cli("source.reconcile", {**PROJECT, "expected_revision": 1, "idempotency_key": filename,
                                          "disk_digest": changed["disk_digest"]}, error="source.conflict")
            path.write_text(generated)
        self.assertEqual(self.inspect()["disk_digest"], project["source_digest"])

        # The working tree is now invalid. An already adopted snapshot remains buildable.
        game = self.source / "src/game.blood"
        original = game.read_text()
        game.write_text(original.replace("frame.action", "missing_action"))
        unadopted = self.inspect()
        self.assertNotEqual(unadopted["disk_digest"], project["source_digest"])
        a = self.build_args(project, "a")
        self.cli("code.build", a, writer="a", error="permission.denied")
        self.cli("code.build", {**a, "source": original}, error="validation.failed")
        self.cli("code.build", {**a, "source_digest": unadopted["disk_digest"]}, error="build.stale")
        self.cli("code.build.receipt", a, writer="a", error="permission.denied")
        self.cli("code.build.receipt", a, error="outcome.unknown")
        self.assertIsNone(self.cli("code.status", PROJECT)["candidate"])
        self.rpc("code.build", a, drop=True)
        receipt = self.cli("code.build.receipt", a)
        self.cli("code.build.receipt", {**a, "profile": "release"}, error="idempotency.conflict")
        self.cli("code.build.receipt", {**a, "source_digest": unadopted["disk_digest"]}, error="idempotency.conflict")
        self.cli("code.build.receipt", {**a, "expected_revision": 2}, error="idempotency.conflict")
        first = self.compile(a)
        self.assertEqual(receipt, first)
        self.assertIsNone(self.cli("code.status", PROJECT)["active"])
        self.cli("code.run", {**PROJECT, "build_digest": first["build_digest"], "frame": FRAME}, error="build.stale")
        start = self.restart_args(a, first)
        self.cli("code.restart.receipt", start, error="outcome.unknown")
        self.rpc("code.restart", start, drop=True)
        self.assertEqual(self.cli("code.restart.receipt", start), first)
        self.assertEqual(self.cli("code.restart", start), first)
        self.active(first, 1)
        batch = {**PROJECT, "build_digest": first["build_digest"], "frame": FRAME, "actions": [1, -3, 0, 1]}
        self.cli("code.play", batch, writer="a", error="permission.denied")
        self.cli("code.play", {**batch, "binary": str(self.root)}, error="validation.failed")
        self.cli("code.play", {**batch, "actions": []}, error="validation.failed")
        trace = self.cli("code.play", batch)
        self.assertEqual([f["tick"] for f in trace["frames"]], [10, 11, 12, 13])
        self.assertEqual(trace["frame"], {"tick": 13, "x": 5, "y": 4, "action": 1})
        # A link to byte-identical code outside the chosen source is still outside the pin.
        binary_dir = self.source / ".ichor-game" / "builds" / first["build_digest"]
        moved = binary_dir.rename(self.root / "moved")
        binary_dir.symlink_to(moved, target_is_directory=True)
        self.cli("code.play", batch, error="build.stale")
        binary_dir.unlink()
        moved.rename(binary_dir)
        self.server.kill()
        self.server.wait(timeout=10)
        self.start("reopened")
        self.assertEqual(self.cli("code.restart", start), first)
        self.assertEqual(self.inspect(), unadopted)
        self.active(first, 1)
        resumed = self.rpc("code.play", {**batch, "frame": trace["frames"][1], "actions": [0, 1]})
        self.assertEqual(resumed, {"frame": trace["frame"], "frames": trace["frames"][2:]})

        game.write_text(game.read_text() + "\n")
        self.cli("source.reconcile", {**PROJECT, "expected_revision": 1, "idempotency_key": "race",
                                     "disk_digest": unadopted["disk_digest"]}, error="source.conflict")
        self.assertEqual(self.inspect()["project_revision"], 1)
        invalid = self.reconcile("invalid")
        failing = self.build_args(invalid, "broken")
        failure = self.cli("code.build", failing, error="build.failed")
        self.assertEqual(failure["source_digest"], invalid["source_digest"])
        self.assertEqual(failure["toolchain_digest"], first["toolchain_digest"])
        self.assertTrue(1 <= len(failure["diagnostics"]) <= 16)
        issue = failure["diagnostics"][0]
        self.assertEqual((issue["code"], issue["severity"]), ("blood.unbound_name", "error"))
        self.assertEqual(issue["location"]["uri"], "src/game.blood")
        self.assertEqual(issue["location"]["line"], 4)
        self.assertGreater(issue["location"]["column"], 0)
        self.active(first, 1)

        module = self.source / "module.json"
        descriptor = json.loads(module.read_text())
        game.write_text(original.replace("+= frame.action", "+= 3 * frame.action"))
        module.write_text(json.dumps({**descriptor, "dependency": "absent"}))
        incompatible = self.reconcile("bad-module")
        self.cli("code.build", self.build_args(incompatible, "missing"), error="build.incompatible")
        self.active(first, 1)

        module.write_text(json.dumps({**descriptor, "version": 2}))
        repaired = self.reconcile("repair")
        stale = self.build_args(repaired, "prepared", "release")
        candidate = self.compile(stale)
        self.assertNotEqual(candidate["catalog_digest"], first["catalog_digest"])
        self.active(first, 1)
        self.publish_content()
        rejected = self.restart_args(stale, candidate)
        self.cli("code.restart", rejected, error="build.stale")
        self.cli("code.restart.receipt", rejected, error="outcome.unknown")
        self.active(first, 1)
        b = self.build_args(repaired, "b", "release")
        self.assertNotEqual(b["content_generation"], a["content_generation"])
        second = self.compile(b)
        self.assertEqual(self.cli("code.restart", self.restart_args(b, second)), second)
        self.assertEqual(second["descriptor"]["version"], 2)
        self.assertEqual(self.cli("code.build", failing, error="build.failed"), failure)
        self.assertEqual(self.cli("code.build.receipt", failing, error="build.failed"), failure)
        self.assertEqual(self.cli("code.build.receipt", a), first)
        self.assertEqual(self.cli("code.restart.receipt", start), first)
        self.assertIsNone(self.cli("code.status", PROJECT)["candidate"])
        self.assertEqual(self.cli("code.restart", start), first)
        self.cli("code.run", {**PROJECT, "build_digest": first["build_digest"], "frame": FRAME}, error="build.stale")
        self.cli("code.play", batch, error="build.stale")
        edited = self.cli("code.play", {**batch, "build_digest": second["build_digest"]})
        self.assertEqual(edited["frame"], {**trace["frame"], "x": 9})
        self.cli("code.reload", PROJECT, error="method.unknown")
        self.active(second, -3)
        self.stop()


if __name__ == "__main__":
    unittest.main()
