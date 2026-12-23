"""Run with python3 tests/ipc/check.py after building both CLIs and servers."""

import json
import os
from pathlib import Path
import select
import socket
import stat
import struct
import subprocess
import tempfile
import time
import unittest


BUILD = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))
SCOPE = {"project_id": "p-demo", "scene_id": "scene-main"}
FAULT = {"phase": "precommit", "writer": "a"}


def request(method, params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 23, "method": method, "params": params}).encode()
    return struct.pack(">I", len(payload)) + payload


def receive(stream, size):
    data = bytearray()
    while len(data) < size:
        part = stream.recv(size - len(data))
        if not part:
            raise EOFError("incomplete frame")
        data.extend(part)
    return data


class LocalIPC(unittest.TestCase):
    def setUp(self):
        # Keep sun_path short on both macOS and Linux.
        tmp = tempfile.TemporaryDirectory(prefix="ichor-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.project = self.base / "project.db"
        self.secrets = []

    def check_output(self, output):
        for secret in self.secrets:
            if secret in output or secret.hex().encode() in output:
                self.fail("grant leaked into process output or project data")

    def start(self, name, development=False):
        self.directory = self.base / name
        executable = "ichord-dev" if development else "ichord"
        args = [BUILD / executable, "--session", self.directory, "--project", self.project]
        if development:
            args.append("--disposable")
        process = subprocess.Popen(
            args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        self.addCleanup(self.reap, process)
        self.process = process
        self.assertTrue(select.select([process.stdout], [], [], 10)[0], "server startup timeout")
        self.assertTrue(process.stdout.readline() == b"ready\n", "server startup failed")
        self.assertEqual(self.directory.stat().st_mode, stat.S_IFDIR | 0o700)
        self.address = str(self.directory / "rpc.sock")
        self.assertEqual(os.lstat(self.address).st_mode, stat.S_IFSOCK | 0o600)
        writers = {"a", "b", "viewer", "owner", "agent"}
        if development:
            writers.add("debug")
        self.assertEqual({path.stem for path in self.directory.glob("*.grant")}, writers)
        for writer in writers:
            path = self.directory / f"{writer}.grant"
            self.assertEqual(path.lstat().st_mode, stat.S_IFREG | 0o600)
            data = path.read_bytes()
            self.assertTrue(len(data) == 72 and data.startswith(b"ICH1"), "bad grant format")
            self.assertEqual(struct.unpack_from(">I", data, 4)[0], process.pid)
            self.assertFalse(data[-32:] in self.secrets, "reused grant")
            self.secrets.append(data[-32:])

    def reap(self, process):
        if process.poll() is None:
            process.kill()
        stdout, stderr = process.communicate(timeout=10)
        self.check_output(stdout + stderr)

    def stop(self):
        self.assertIs(self.cli("owner", "server.stop", {}), True)
        self.assertEqual(self.process.wait(timeout=10), 0)
        self.assertFalse(self.directory.exists(), "shutdown left endpoint files")
        self.check_output(self.project.read_bytes())

    def cli(self, writer, method, params, *, debug=False, error=None, status=0):
        binary = BUILD / ("ichor-debug" if debug else "ichor")
        grant = self.directory / f"{writer}.grant"
        result = subprocess.run(
            [binary, "--endpoint", grant, "--json", method, json.dumps(params)],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=15,
        )
        self.check_output(result.stdout + result.stderr)
        self.assertEqual(result.returncode, status, f"{writer} {method}")
        document = json.loads(result.stdout)
        self.assertEqual(document["operation"], method)
        self.assertEqual(document["jsonrpc"], "2.0")
        self.assertEqual(document["id"], 1)
        if error:
            self.assertEqual(document["error"]["data"]["code"], error)
            self.assertNotIn("result", document)
            return None
        return document["result"]

    def connect(self):
        stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        stream.settimeout(10)
        stream.connect(self.address)
        return stream

    def rejected(self, wire):
        with self.connect() as stream:
            stream.sendall(wire)
            stream.shutdown(socket.SHUT_WR)
            try:
                self.assertFalse(stream.recv(1), "invalid frame reached RPC")
            except ConnectionResetError:
                pass
        self.assertIsNone(self.process.poll(), "server died on rejected frame")

    def test_cli_and_rpc_share_discovery_pages(self):
        self.start("discovery")

        def discover(params):
            with self.connect() as stream:
                stream.sendall((self.directory / "a.grant").read_bytes() + request("control.discover", params))
                size = struct.unpack(">I", receive(stream, 4))[0]
                raw = receive(stream, size)
            self.check_output(raw)
            reply = json.loads(raw)
            self.assertEqual((reply["jsonrpc"], reply["id"]), ("2.0", 23))
            return reply

        first = self.cli("a", "control.discover", {"limit": 2})
        self.assertEqual(discover({"limit": 2})["result"], first)
        page = {"limit": 2, "cursor": first["next"]}
        second = discover(page)["result"]
        self.assertEqual(self.cli("a", "control.discover", page), second)
        self.assertNotEqual(first["entries"], second["entries"])
        invalid = {"cursor": "unrelated"}
        error = discover(invalid)["error"]
        self.assertEqual(error["data"]["code"], "catalog.cursor_invalid")
        self.cli("a", "control.discover", invalid, error=error["data"]["code"], status=1)
        self.stop()

    def test_malformed_and_stalled_peers(self):
        self.start("session")
        initial = self.cli("a", "session.snapshot", SCOPE)
        grant = (self.directory / "a.grant").read_bytes()
        forged = grant[:-1] + bytes([grant[-1] ^ 1])
        stop = request("server.stop", {})
        self.rejected(forged + stop)
        self.rejected(grant + struct.pack(">I", 1_048_577))
        self.rejected(grant + stop[:-1])
        self.rejected(grant + struct.pack(">I", 1) + b"\xff")
        with self.connect() as stalled:
            stalled.sendall(grant[:10])
            start = time.monotonic()
            # Queue another client behind this one, then abort before accept.
            # Darwin can report EINVAL for that queue entry.
            with self.connect():
                pass
            self.assertFalse(stalled.recv(1), "stalled peer received a reply")
            self.assertGreaterEqual(time.monotonic() - start, 4)
        self.cli("a", "server.stop", {}, error="capability.denied", status=4)
        self.cli("viewer", "session.snapshot", SCOPE, error="capability.denied", status=4)
        self.assertEqual(self.cli("b", "session.snapshot", SCOPE), initial)
        self.stop()

    def test_lost_reply_crash_and_writer_resume(self):
        self.start("first")
        prior = (self.directory / "a.grant").read_bytes()
        params = dict(SCOPE, target="project", expected_revision=0, content_generation="cg-1",
                      idempotency_key="ipc-1", commands=[
                          {"op": "entity.rename", "object": {"object_id": "root"}, "name": "Door"}
                      ])
        with self.connect() as stream:
            stream.sendall(prior + request("edit.apply", params))
            # Discard the entire reply payload after the server starts responding.
            self.assertGreater(struct.unpack(">I", receive(stream, 4))[0], 0)
        observed = self.cli("b", "session.snapshot", SCOPE)
        self.assertEqual(observed["revision"], 1)
        self.assertEqual(observed["objects"][0]["name"], "Door")
        receipt = self.cli("a", "edit.apply", params)
        query = dict(SCOPE, idempotency_key="ipc-1")
        self.assertEqual(self.cli("a", "transaction.get", query), receipt)
        self.cli("b", "transaction.get", query, error="outcome.unknown", status=5)
        self.process.kill()
        self.process.wait(timeout=10)
        self.cli("a", "session.snapshot", SCOPE, error="cli.transport_unavailable", status=5)
        self.start("second")
        self.rejected(prior + request("edit.apply", params))
        self.assertEqual(self.cli("a", "edit.apply", params), receipt)
        self.assertEqual(self.cli("a", "session.snapshot", SCOPE), observed)
        events = self.cli("b", "transaction.list", dict(SCOPE, after_sequence=0))["events"]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["writer"], "a")
        self.assertEqual(events[0]["transaction_id"], receipt["transaction_id"])
        grant = self.directory / "a.grant"
        revoked = grant.read_bytes()
        grant.unlink()
        self.rejected(revoked + request("transaction.get", query))
        self.assertEqual(self.cli("b", "session.snapshot", SCOPE), observed)
        self.stop()

    def test_exclusive_project_and_disposable_separation(self):
        self.start("main")
        self.assertEqual(self.project.read_bytes()[:16], b"SQLite format 3\0")
        self.assertEqual(self.project.stat().st_mode, stat.S_IFREG | 0o600)
        initial = self.cli("owner", "session.snapshot", SCOPE)
        second = self.base / "second"
        for project in [self.project, os.path.relpath(self.project)]:
            with self.subTest(project=project):
                result = subprocess.run(
                    [BUILD / "ichord", "--session", second, "--project", project],
                    stdin=subprocess.DEVNULL, capture_output=True, timeout=15,
                )
                self.assertEqual(result.returncode, 3)
                self.assertFalse(second.exists())
        self.stop()
        saved = self.project.read_bytes()
        result = subprocess.run(
            [BUILD / "ichord-dev", "--session", second, "--project", self.project, "--disposable"],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 4)
        self.assertFalse(second.exists())
        self.assertEqual(self.project.read_bytes(), saved)
        self.start("recovered")
        self.assertEqual(self.cli("owner", "session.snapshot", SCOPE), initial)
        self.stop()

    def test_delegation_does_not_grant_project_access(self):
        self.start("delegated")
        for method, params in [
            ("server.stop", {}),
            ("session.snapshot", SCOPE),
            ("diagnostics.report", {}),
            ("presentation.inspect", {"workspace_id": "p-demo"}),
            ("point.grant", {}),
        ]:
            with self.subTest(method=method):
                self.cli("agent", method, params, error="capability.denied", status=4)
        allowed = self.cli("agent", "control.discover", {
            "ids": ["point.inspect", "point.grant", "session.snapshot", "presentation.inspect"]
        })
        self.assertEqual([op["id"] for op in allowed["entries"]], ["point.inspect"])
        self.stop()

    def test_debug_grant_separation(self):
        self.start("development", development=True)
        self.cli("debug", "debug.fault.arm", FAULT, error="capability.denied", status=4)
        self.cli("a", "debug.fault.arm", FAULT, debug=True, error="capability.denied", status=4)
        self.assertFalse(self.cli("debug", "debug.fault.inspect", {}, debug=True)["armed"])
        self.assertTrue(self.cli("debug", "debug.fault.arm", FAULT, debug=True)["armed"])
        before = self.cli("b", "session.snapshot", SCOPE)
        params = dict(SCOPE, target="project", expected_revision=0, content_generation="cg-1",
                      commands=[
                          {"op": "entity.rename", "object": {"object_id": "root"}, "name": "Door"},
                          {"op": "component.set", "object": {"object_id": "root"},
                           "type": "Transform", "field": "position", "value": [1, 2, 3]},
                      ])
        plan = self.cli("a", "author.batch.plan", params)
        apply = dict(params, idempotency_key="fault-test", digest=plan["digest"])
        self.cli("a", "author.batch.apply", apply, error="fault.precommit", status=1)
        self.assertTrue(self.cli("debug", "debug.fault.inspect", {}, debug=True)["consumed"])
        self.assertEqual(self.cli("b", "session.snapshot", SCOPE), before)
        self.process.kill()
        self.process.wait(timeout=10)
        self.start("reopened", development=True)
        self.assertEqual(self.cli("a", "session.snapshot", SCOPE), before)
        self.cli("a", "transaction.get", dict(SCOPE, idempotency_key="fault-test"),
                 error="outcome.unknown", status=5)
        committed = self.cli("a", "author.batch.apply", apply)
        self.assertEqual(self.cli("a", "author.batch.apply", apply), committed)
        after = self.cli("b", "session.snapshot", SCOPE)
        self.assertEqual(after["revision"], 1)
        self.assertEqual(after["objects"][0]["name"], "Door")
        self.assertEqual(after["objects"][0]["position"], [1, 2, 3])
        self.stop()

    def test_production_raw_debug_rejection(self):
        self.start("production")
        initial = self.cli("a", "session.snapshot", SCOPE)
        owner = (self.directory / "owner.grant").read_bytes()
        with self.connect() as stream:
            stream.sendall(owner + request("debug.fault.arm", FAULT))
            size = struct.unpack(">I", receive(stream, 4))[0]
            self.assertLessEqual(size, 16_777_216)
            response = json.loads(receive(stream, size))
        self.assertEqual(response["id"], 23)
        self.assertEqual(response["error"]["data"]["code"], "method.unknown")
        self.assertEqual(self.cli("a", "session.snapshot", SCOPE), initial)
        self.stop()


if __name__ == "__main__":
    unittest.main()
