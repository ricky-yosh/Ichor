"""Run with python3 tests/preview/check.py against the ordinary CLI and server."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import select
import subprocess
import tempfile
import threading
import unittest


BUILD = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))
SCOPE = {"project_id": "p-demo", "scene_id": "scene-main"}
PROJECT = dict(SCOPE, target="project", content_generation="cg-1")
MOVE = {"op": "component.set", "object": {"object_id": "root"},
        "type": "Transform", "field": "position", "value": [0, 2, 0]}


class Preview(unittest.TestCase):
    def setUp(self):
        # A new grant directory per incarnation keeps old socket names unusable.
        folder = tempfile.TemporaryDirectory(prefix="preview-", dir="/tmp")
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.start("first")

    def start(self, name):
        self.session = self.base / name
        self.server = subprocess.Popen(
            [BUILD / "ichord", "--session", self.session, "--project", self.base / "project.db"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 30)[0], "startup timeout")
        if self.server.stdout.readline() != b"ready\n":
            self.fail(f"server exited before ready (exit {self.server.wait(timeout=30)})")

    @staticmethod
    def reap(server):
        if server.poll() is None:
            server.kill()
        server.communicate(timeout=30)

    def restart(self):
        self.server.kill()
        self.server.wait(timeout=30)
        self.start("second")

    def request(self, method, params, writer="a", *, lose_reply=False):
        result = subprocess.run(
            [BUILD / "ichor", "--endpoint", self.session / f"{writer}.grant",
             "--json", method, json.dumps(params)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL if lose_reply else subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=30,
        )
        if lose_reply:
            self.assertEqual(result.returncode, 0)
            return
        document = json.loads(result.stdout)
        self.assertEqual(document["operation"], method)
        self.assertEqual(document["jsonrpc"], "2.0")
        self.assertEqual(document["id"], 1)
        if "error" in document:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("result", document)
            return document["error"]["data"]["code"], None
        self.assertEqual(result.returncode, 0)
        self.assertEqual(document["status"], "succeeded")
        return "", document["result"]

    def call(self, method, params, writer="a", *, error=""):
        code, result = self.request(method, params, writer)
        self.assertEqual(code, error, method)
        return result

    def trial(self, writer="a", revision=0, **binding):
        edit = dict(PROJECT, expected_revision=revision, commands=[MOVE], **binding)
        plan = self.call("author.batch.plan", edit, writer)
        start = dict(edit, commands=plan["commands"], digest=plan["digest"], idempotency_key="play")
        opened = self.call("preview.start", start, writer)
        self.assertEqual(opened["digest"], plan["digest"])
        self.assertEqual(opened["base_revision"], revision)
        self.assertTrue(opened["trial_id"])
        return {"trial_id": opened["trial_id"], "digest": plan["digest"], "idempotency_key": "keep"}

    def observe(self, revision, position):
        scene = self.call("session.snapshot", SCOPE, "b")
        self.assertEqual(scene["revision"], revision)
        self.assertEqual(scene["objects"][0]["position"], position)
        self.assertEqual(scene["content_generation"], "cg-1")
        stream = self.call("transaction.list", dict(SCOPE, after_sequence=0), "b")
        self.assertEqual(stream["cursor"]["sequence"], revision)
        self.assertEqual(len(stream["events"]), revision)
        return stream["events"]

    def test_private_doorway_and_crash_before_accept(self):
        methods = ["preview.start", "preview.get", "preview.step", "preview.discard", "preview.accept"]
        catalog = self.call("control.discover", {"ids": methods})
        self.assertEqual({e["id"] for e in catalog["entries"]}, set(methods))
        initial = self.call("session.snapshot", SCOPE, "b")
        accept = self.trial()
        trial = {"trial_id": accept["trial_id"]}
        self.call("preview.get", trial, "b", error="preview.missing")
        self.call("preview.accept", accept, "b", error="preview.missing")
        self.call("preview.get", trial, "viewer", error="capability.denied")
        for tick, action in enumerate(["forward"] * 4 + ["save", "back", "external", "load"], 1):
            frame = self.call("preview.step", dict(trial, input=action))
            self.assertEqual(frame["base"]["tick"], tick)
            self.assertEqual(frame["candidate"]["tick"], tick)
            self.assertFalse(frame["base"]["pickup"])
            self.assertEqual(frame["candidate"]["pickup"], tick >= 4)
            if tick == 4:
                self.assertTrue(frame["base"]["blocked"])
                self.assertEqual(frame["candidate"]["event"], "pickup")
            self.assertEqual(self.call("session.snapshot", SCOPE, "b"), initial)
            self.observe(0, [0, 0, 0])
        self.assertEqual(frame["candidate"]["player"], 2)
        self.assertTrue(frame["candidate"]["saved"])
        self.assertEqual(frame["candidate"]["blocked_writes"], 3)
        self.restart()
        self.call("preview.step", dict(trial, input="external"), error="preview.closed")
        self.call("preview.accept", accept, error="preview.closed")
        self.observe(0, [0, 0, 0])

    def test_stale_candidate_cannot_replace_another_writers_edit(self):
        accept = self.trial()
        self.call("preview.accept", dict(accept, digest="changed"), error="conflict.plan_digest")
        rename = {"op": "entity.rename", "object": {"object_id": "root"}, "name": "Peer"}
        self.call("edit.apply", dict(PROJECT, expected_revision=0, idempotency_key="rename",
                                     commands=[rename]), "b")
        self.call("preview.accept", accept, error="conflict.stale_revision")
        event, = self.observe(1, [0, 0, 0])
        self.assertEqual(event["writer"], "b")
        self.assertEqual(self.call("state.get", dict(SCOPE, object_id="root"))["name"], "Peer")

    def test_crash_after_accept_with_lost_client_reply_then_undo(self):
        accept = self.trial()
        self.request("preview.accept", accept, lose_reply=True)
        self.restart()
        receipt = self.call("preview.accept", accept)
        self.assertEqual(self.call("transaction.get", dict(SCOPE, idempotency_key="keep")), receipt)
        event, = self.observe(1, [0, 2, 0])
        self.assertEqual(event["transaction_id"], receipt["transaction_id"])
        self.assertEqual(event["operation"], "preview.accept")
        self.assertEqual(event["writer"], "a")
        self.call("preview.accept", dict(accept, idempotency_key="other"), error="preview.closed")
        self.call("edit.undo", dict(PROJECT, expected_revision=1, idempotency_key="undo"))
        self.observe(2, [0, 0, 0])
        self.call("edit.redo", dict(PROJECT, expected_revision=2, idempotency_key="redo"))
        self.assertEqual(self.call("preview.accept", accept), receipt)
        self.observe(3, [0, 2, 0])

    def compete(self, requests, first):
        # Complete one CLI request before starting its rival to force each
        # order. Separate overlapping runs exercise contention at the server.
        if first is not None:
            replies = [None, None]
            for index in (first, 1 - first):
                replies[index] = self.request(*requests[index])
            return replies
        barrier = threading.Barrier(2, timeout=30)

        def submit(item):
            barrier.wait()
            return self.request(*item)

        with ThreadPoolExecutor(max_workers=2) as workers:
            return list(workers.map(submit, requests))

    def race(self, competitor, first=None):
        accept = self.trial()
        competing = (dict(accept, idempotency_key="second") if competitor == "preview.accept"
                     else {"trial_id": accept["trial_id"]})
        requests = [("preview.accept", accept), (competitor, competing)]
        replies = self.compete(requests, first)
        self.assertCountEqual([code for code, _ in replies], ["", "preview.closed"])
        index = next(i for i, (code, _) in enumerate(replies) if not code)
        if first is not None:
            self.assertEqual(index, first)
        method, params = requests[index]
        self.restart()
        self.assertEqual(self.call(method, params), replies[index][1])
        self.call(*requests[1 - index], error="preview.closed")
        if method == "preview.accept":
            self.observe(1, [0, 2, 0])
        else:
            self.observe(0, [0, 0, 0])

    def delegate(self, revision):
        scope = dict(SCOPE, expected_revision=revision, content_generation="cg-1")
        reference = dict(object_id="root", placement_id="root", attachment="surface", reach="instance")
        grant = dict(scope, writer="agent", instruction="Move this crate", reference=reference,
                     operations=["component.set"], trial=True, commit=True, idempotency_key="delegate")
        issued = self.call("point.grant", grant)
        binding = dict(task_id=issued["task_id"], binding_version=issued["binding_version"])
        accept = self.trial("agent", revision, **binding)
        return accept, binding

    def test_correcting_a_played_binding_stops_accept_at_the_same_revision(self):
        create = dict(op="entity.create", parent={"object_id": "root"}, temp_id="rail", name="Railing")
        saved = self.call("edit.apply", dict(PROJECT, expected_revision=0, commands=[create],
                                            idempotency_key="create"))
        railing = saved["allocated"]["rail"]
        accept, binding = self.delegate(1)
        self.call("preview.step", dict(trial_id=accept["trial_id"], input="forward"), "agent")
        reference = dict(object_id=railing, placement_id="root", attachment="surface", reach="instance")
        correct = dict(SCOPE, expected_revision=1, content_generation="cg-1", reference=reference,
                       idempotency_key="correct", **binding)
        updated = self.call("point.correct", correct)
        self.assertEqual(updated["reference"]["object_id"], railing)
        self.assertEqual(updated["binding_version"], binding["binding_version"] + 1)
        self.call("preview.accept", accept, "agent", error="conflict.stale_binding")
        event, = self.observe(1, [0, 0, 0])
        self.assertEqual(event["transaction_id"], saved["transaction_id"])

    def revocation(self, first=None):
        accept, binding = self.delegate(0)
        self.call("preview.step", dict(trial_id=accept["trial_id"], input="forward"), "agent")
        revoke = dict(binding, idempotency_key="revoke")
        requests = [("preview.accept", accept, "agent"), ("point.revoke", revoke)]
        edit, closure = self.compete(requests, first)
        if first is not None:
            self.assertEqual(edit[0], "" if first == 0 else "task.revoked")
        self.assertEqual(closure[0], "")
        self.assertTrue(closure[1]["revoked"])
        self.restart()
        if edit[0]:
            self.assertEqual(edit[0], "task.revoked")
            self.call("preview.accept", accept, "agent", error="preview.closed")
            self.observe(0, [0, 0, 0])
        else:
            self.assertEqual(self.call("preview.accept", accept, "agent"), edit[1])
            event, = self.observe(1, [0, 2, 0])
            self.assertEqual(event["writer"], "agent")

    def test_accept_against_revocation(self):
        self.revocation()

    def test_accept_before_revocation(self):
        self.revocation(first=0)

    def test_revocation_before_accept(self):
        self.revocation(first=1)

    def test_two_accept_keys(self):
        self.race("preview.accept")

    def test_accept_against_discard(self):
        self.race("preview.discard")

    def test_accept_before_discard(self):
        self.race("preview.discard", first=0)

    def test_discard_before_accept(self):
        self.race("preview.discard", first=1)


if __name__ == "__main__":
    unittest.main()
