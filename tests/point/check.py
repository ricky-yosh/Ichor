"""Run python3 tests/point/check.py against build/ichord and build/ichor."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import select
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import unittest


BUILD = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))
SCOPE = {"project_id": "p-demo", "scene_id": "scene-main"}
BASE = dict(SCOPE, content_generation="cg-1")
PROJECT = dict(BASE, target="project")
INSTRUCTION = "Place the lamp here"


def receive(stream, size):
    data = bytearray()
    while len(data) < size:
        chunk = stream.recv(size - len(data))
        if not chunk:
            raise EOFError("incomplete RPC frame")
        data.extend(chunk)
    return data


def authenticate(stream, directory, writer, pid):
    """Send only this fixture's packet to the exact child that issued it."""
    if sys.platform == "darwin":
        peer = stream.getsockopt(0, 2)  # SOL_LOCAL, LOCAL_PEERPID
    else:
        peer, uid, _ = struct.unpack("3i", stream.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        if uid != os.geteuid():
            raise PermissionError("unexpected RPC owner")
    if peer != pid:
        raise PermissionError("unexpected RPC server")
    endpoint = (directory / "rpc.sock").lstat()
    packet = bytearray(72)
    fd = os.open(directory / f"{writer}.grant", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        file = os.fstat(fd)
        if (endpoint.st_mode != stat.S_IFSOCK | 0o600 or endpoint.st_uid != os.geteuid()
                or file.st_mode != stat.S_IFREG | 0o600 or file.st_uid != os.geteuid()
                or file.st_nlink != 1 or file.st_size != len(packet)
                or os.readv(fd, [packet]) != len(packet)
                or struct.unpack_from(">4sIQ16xQ", packet) != (b"ICH1", pid, endpoint.st_ino, file.st_ino)):
            raise PermissionError("invalid local fixture")
        stream.sendall(packet)
    finally:
        packet[:] = bytes(len(packet))
        os.close(fd)


class Point(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="point-", dir="/tmp")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.start("first")

    @staticmethod
    def reap(process):
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=30)

    def start(self, name):
        self.session = self.root / name
        self.server = subprocess.Popen(
            [BUILD / "ichord", "--session", self.session, "--project", self.root / "project"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 30)[0], "startup timeout")
        self.assertTrue(self.server.stdout.readline() == b"ready\n", "server failed to start")

    def rpc(self, method, params, writer="owner", *, lose=False):
        body = json.dumps(dict(jsonrpc="2.0", id=23, method=method, params=params)).encode()
        self.assertLessEqual(len(body), 1_048_576)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as stream:
            stream.settimeout(30)
            stream.connect(str(self.session / "rpc.sock"))
            authenticate(stream, self.session, writer, self.server.pid)
            stream.sendall(struct.pack(">I", len(body)) + body)
            size, = struct.unpack(">I", receive(stream, 4))
            self.assertTrue(0 < size <= 16_777_216)
            if lose:
                return
            reply = json.loads(receive(stream, size))
        self.assertEqual(reply["jsonrpc"], "2.0")
        self.assertEqual(reply["id"], 23)
        self.assertFalse("error" in reply, method)
        return reply["result"]

    def request(self, method, params, writer="owner"):
        # Keep instructions and private references out of argv and failure logs.
        result = subprocess.run(
            [BUILD / "ichor", "--endpoint", self.session / f"{writer}.grant", "--json", method, "-"],
            input=json.dumps(params).encode(), capture_output=True, timeout=30,
        )
        self.assertTrue(result.stderr == b"", method)
        doc = json.loads(result.stdout)
        self.assertEqual(doc["operation"], method)
        self.assertEqual((doc["jsonrpc"], doc["id"]), ("2.0", 1))
        error = doc.get("error", {}).get("data", {}).get("code", "")
        self.assertEqual(result.returncode == 0, not error, method)
        if error:
            self.assertFalse("result" in doc, method)
            self.assertTrue(doc["error"]["data"].get("details") is None, method)
            return error, None
        self.assertEqual(doc["status"], "succeeded")
        return "", doc["result"]

    def cli(self, method, params, writer="owner", *, error=""):
        code, value = self.request(method, params, writer)
        self.assertEqual(code, error, method)
        return value

    def setup_lamp(self):
        methods = {"point.resolve", "point.grant", "point.inspect", "point.correct", "point.revoke"}
        catalog = self.cli("control.discover", {"ids": sorted(methods)})
        self.assertEqual({op["id"] for op in catalog["entries"]}, methods)
        commands = []
        for deck in ["east", "west"]:
            commands.append(dict(op="entity.create", temp_id=deck, parent={"object_id": "root"}, name="Balcony"))
            for surface in ["floor", "rail"]:
                commands.append(dict(op="entity.create", temp_id=f"{deck}-{surface}",
                                     parent={"temp_id": deck}, name=surface))
        made = self.cli("edit.apply", dict(PROJECT, expected_revision=0, commands=commands, idempotency_key="scene"))
        ids = made["allocated"]

        def pick(deck, surface):
            ref = dict(object_id=ids[f"{deck}-{surface}"], placement_id=ids[deck],
                       attachment="surface", reach="instance")
            query = dict(BASE, expected_revision=1, reference=ref)
            self.assertEqual(self.cli("point.resolve", query), query)
            self.assertEqual(self.rpc("point.resolve", query), query)
            return ref

        self.floor = pick("east", "floor")
        self.rail = pick("east", "rail")
        self.assertNotEqual(self.floor, pick("west", "floor"))
        bad = dict(self.floor, placement_id=ids["west"])
        self.cli("point.resolve", dict(BASE, expected_revision=1, reference=bad), error="reference.missing")
        request = dict(BASE, expected_revision=1, reference=self.floor, writer="agent",
                       instruction=INSTRUCTION, commit=True, idempotency_key="grant")
        task = self.cli("point.grant", request)
        self.task = {"task_id": task["task_id"]}
        self.assertEqual(task["binding_version"], 1)
        self.cli("point.inspect", self.task, "b", error="capability.denied")
        self.assertTrue(self.rpc("point.inspect", self.task, "agent") == task)
        create = dict(op="entity.create", temp_id="light", parent={"object_id": self.floor["object_id"]}, name="Lamp")
        self.direct = dict(PROJECT, expected_revision=1, commands=[create], idempotency_key="direct")
        self.bound = dict(self.direct, **self.task, binding_version=1, idempotency_key="apply")
        plan = self.cli("author.batch.plan", self.bound, "agent")
        self.assertTrue(self.rpc("author.batch.plan", self.bound, "agent") == plan)
        self.apply = dict(self.bound, commands=plan["commands"], digest=plan["digest"])

    def correct(self, revision):
        update = dict(BASE, **self.task, expected_revision=revision, binding_version=1,
                      idempotency_key="correct", reference=self.rail)
        self.rpc("point.correct", update, lose=True)
        corrected = self.cli("point.correct", update)
        self.assertEqual(corrected["binding_version"], 2)
        self.assertEqual(corrected["reference"], self.rail)
        self.assertTrue(corrected["instruction"] == INSTRUCTION)
        self.assertTrue(self.rpc("point.inspect", self.task, "agent") == corrected)

    def test_correction_first(self):
        self.setup_lamp()
        before = self.cli("session.snapshot", SCOPE)
        self.correct(1)
        self.cli("author.batch.apply", self.apply, "agent", error="conflict.stale_binding")
        self.cli("edit.apply", dict(self.bound, idempotency_key="fresh"), "agent", error="conflict.stale_binding")
        self.cli("edit.apply", self.direct, "agent", error="capability.denied")
        again = dict(BASE, **self.task, expected_revision=1, binding_version=2,
                     idempotency_key="again", reference=self.floor)
        self.cli("point.correct", again)
        self.cli("author.batch.apply", self.apply, "agent", error="conflict.stale_binding")
        self.cli("author.batch.apply", dict(self.apply, binding_version=3), "agent", error="conflict.plan_digest")
        self.cli("point.revoke", dict(self.task, binding_version=3, idempotency_key="close"))
        self.cli("edit.apply", dict(self.bound, binding_version=3), "agent", error="task.revoked")
        self.cli("edit.apply", self.direct, "agent", error="capability.denied")
        self.assertEqual(self.cli("session.snapshot", SCOPE), before)
        self.assertEqual(self.cli("edit.apply", self.direct)["revision"], 2)

    def test_commit_first(self):
        self.setup_lamp()
        self.rpc("author.batch.apply", self.apply, "agent", lose=True)
        self.correct(2)
        receipt = self.cli("author.batch.apply", self.apply, "agent")
        self.assertEqual(receipt["revision"], 2)
        lookup = dict(SCOPE, **self.task, binding_version=1, idempotency_key=self.apply["idempotency_key"])
        self.assertTrue(self.cli("transaction.get", lookup, "agent") == receipt)
        self.server.kill()
        self.server.wait(timeout=30)
        self.start("second")
        self.assertTrue(self.rpc("author.batch.apply", self.apply, "agent") == receipt)
        self.assertTrue(self.rpc("transaction.get", lookup, "agent") == receipt)
        self.cli("transaction.get", dict(lookup, binding_version=2), "agent", error="outcome.unknown")
        stripped = dict(SCOPE, idempotency_key=lookup["idempotency_key"])
        self.cli("transaction.get", stripped, "agent", error="capability.denied")
        self.cli("point.inspect", self.task, "agent", error="capability.denied")
        event, = self.cli("transaction.list", dict(SCOPE, after_sequence=1))["events"]
        self.assertEqual(event["transaction_id"], receipt["transaction_id"])
        self.assertEqual(event["writer"], "agent")
        self.assertFalse(INSTRUCTION in json.dumps(event) or self.task["task_id"] in json.dumps(event))
        light = self.cli("state.get", dict(SCOPE, object_id=receipt["allocated"]["light"]))
        self.assertEqual(light["parent_id"], self.floor["object_id"])
        undo = dict(PROJECT, expected_revision=2, idempotency_key="undo", transaction_id=receipt["transaction_id"])
        self.assertEqual(self.cli("edit.undo", undo)["revision"], 3)

    def test_two_clients_race_at_the_same_revision(self):
        self.setup_lamp()
        ready = threading.Barrier(2, timeout=30)
        correction = dict(BASE, **self.task, expected_revision=1, binding_version=1,
                          idempotency_key="race", reference=self.rail)

        def submit(*args):
            ready.wait()
            return self.request(*args)

        with ThreadPoolExecutor(max_workers=2) as workers:
            a = workers.submit(submit, "point.correct", correction, "owner")
            b = workers.submit(submit, "author.batch.apply", self.apply, "agent")
            corrected, applied = a.result()[0], b.result()[0]
        self.assertIn((corrected, applied), [
            ("", "conflict.stale_binding"), ("conflict.stale_revision", ""),
        ])
        events = self.cli("transaction.list", dict(SCOPE, after_sequence=1))["events"]
        self.assertEqual(len(events), 1 if not applied else 0)
        if corrected:
            self.correct(2)
        binding = self.cli("point.inspect", self.task, "agent")
        self.assertEqual(binding["binding_version"], 2)
        self.assertEqual(binding["reference"], self.rail)

    def test_replay_same_tick(self):
        for genre, ticks, controls in [
            ("roguelike", 60, [(1, "right", True), (60, "interact", True)]),
            ("shooter", 36, [(1, "up", True), (11, "up", False), (11, "right", True),
                             (36, "right", False), (36, "attack", True)]),
        ]:
            scope = dict(project_id="p-demo", expected_revision=0, content_generation="cg-1")
            inputs = [dict(tick=t, action=a, pressed=p) for t, a, p in controls]
            run = self.cli("game.run", dict(scope, genre=genre, seed=101, ticks=ticks, inputs=inputs))
            replay = self.rpc("game.replay", dict(scope, recording=run["recording"]))
            events = replay["recording"]["ticks"][-1]["events"]
            self.assertGreaterEqual(len(events), 2)
            self.assertEqual(events[0]["emitter"] == events[-1]["emitter"], genre == "shooter")
            for event in events:
                occurrence = dict(run_id=replay["run_id"], tick=ticks, phase=event["phase"], domain="gameplay",
                                  emitter=event["emitter"], ordinal=event["sequence"])
                ref = dict(object_id=event["emitter"], placement_id=replay["run_id"],
                           attachment="event", reach="take", occurrence=occurrence)
                query = dict(BASE, expected_revision=0, reference=ref)
                self.assertEqual(self.cli("point.resolve", query), query)
                self.assertEqual(self.rpc("point.resolve", query), query)


if __name__ == "__main__":
    unittest.main()
