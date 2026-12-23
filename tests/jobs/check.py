"""Run python3 tests/jobs/check.py after building the ordinary CLI and server."""

import hashlib
import io
import json
from pathlib import Path
import select
import subprocess
import tempfile
import unittest
import wave


BUILD = Path(__file__).resolve().parents[2] / "build"
PROJECT = {"project_id": "p-demo"}
SCENE = {**PROJECT, "scene_id": "scene-main"}
HEAD = {**PROJECT, "revision": 0, "content_generation": "cg-1"}
RUN = {**PROJECT, "expected_revision": 0, "content_generation": "cg-1", "genre": "roguelike",
       "seed": 101, "ticks": 16, "capture": True, "inputs": [{"tick": 1, "action": "right", "pressed": True}]}


def sha(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def submit(operation, key, params, head=HEAD):
    return {**head, "operation": operation, "idempotency_key": key, "input": params}


class Jobs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ij-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.source = self.base / "source"
        self.packages = self.base / "exports"
        self.start("first")

    def start(self, name):
        self.session = self.base / name
        self.server = subprocess.Popen([
            BUILD / "ichord", "--session", self.session, "--project", self.base / "project.db",
            "--trusted-source", self.source, "--export-root", self.packages,
        ], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 30)[0], "startup timeout")
        if self.server.stdout.readline() != b"ready\n":
            self.fail(f"server failed to start ({self.server.wait(timeout=5)})")

    def reap(self, process):
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=15)

    def restart(self, name):
        self.reap(self.server)
        self.start(name)

    def rpc(self, method, params, *, writer="owner", status=0, error=None, out=None, lost=False):
        cmd = [BUILD / "ichor", "--endpoint", self.session / f"{writer}.grant", "--json", method, "-"]
        if out:
            cmd.extend(["--out", out])
        proc = subprocess.run(cmd, input=json.dumps(params, separators=(",", ":")).encode(), timeout=180,
                              stdout=subprocess.DEVNULL if lost else subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(proc.returncode, status, f"{method} {(proc.stdout or b'')[:500]!r}")
        if lost:
            return
        doc = json.loads(proc.stdout)
        self.assertEqual((doc["jsonrpc"], doc["id"], doc["operation"]), ("2.0", 1, method))
        if error:
            self.assertEqual(doc["error"]["data"]["code"], error)
            self.assertNotIn("result", doc)
            return
        return doc["result"]

    def download(self, artifact, name):
        path = self.base / name
        params = {"artifact_id": artifact["id"], "expected_hash": artifact["hash"]}
        summary = self.rpc("artifact.get", params, out=path)
        data = path.read_bytes()
        self.assertEqual((summary["hash"], summary["bytes"]), (sha(data), len(data)))
        self.assertEqual(artifact["hash"], sha(data))
        if "bytes" in artifact:
            self.assertEqual(artifact["bytes"], len(data))
        return data

    def queue(self, request):
        accepted = self.rpc("job.submit", request)
        self.assertEqual(accepted["status"], "queued")
        return {"job_id": accepted["job_id"]}

    def cancel(self, request):
        job = self.queue(request)
        key = "cancel-" + request["idempotency_key"]
        cancelled = self.rpc("job.cancel", {**job, "idempotency_key": key}, status=6)
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertIsNone(cancelled["artifact"])
        self.assertEqual(self.rpc("job.execute", job, status=6), cancelled)
        self.assertEqual(self.rpc("job.submit", request, status=6), cancelled)

    def test_job_stream_resumes_without_duplicate_terminals(self):
        initial = self.rpc("job.changes", {})
        self.assertTrue(initial["snapshot"])
        self.assertEqual(initial["entries"], [])
        self.rpc("job.changes", {}, writer="agent", status=4, error="capability.denied")
        self.cancel(submit("game.run", "stop", RUN))
        query = {"cursor": initial["cursor"]}
        delta = self.rpc("job.changes", query)
        self.assertFalse(delta["snapshot"])
        self.assertEqual(delta, self.rpc("job.changes", query))
        queued, terminal = delta["entries"]
        self.assertEqual([queued["kind"], terminal["kind"]], ["job.progress", "job.terminal"])
        self.assertEqual([queued["sequence"], terminal["sequence"]], [1, 2])
        self.assertEqual(terminal["job"]["status"], "cancelled")
        self.assertEqual(queued["job"]["job_id"], terminal["job"]["job_id"])
        self.assertEqual(self.rpc("job.changes", {"cursor": delta["cursor"]})["entries"], [])
        self.restart("resumed")
        self.rpc("job.changes", {"cursor": delta["cursor"]}, status=1, error="cursor.invalid")
        baseline = self.rpc("job.changes", {})
        self.assertTrue(baseline["snapshot"])
        self.assertEqual([e["job"] for e in baseline["entries"]], [terminal["job"]])
        self.assertEqual(self.rpc("job.get", {"job_id": terminal["job"]["job_id"]}, status=6), terminal["job"])

    def test_capture_recovery_replay_and_expiry(self):
        query = {"ids": ["job.submit"], "projection": ["params"], "max_depth": 16}
        catalog = self.rpc("control.discover", query)
        variants = catalog["entries"][0]["params"]["anyOf"]
        operations = {p["properties"]["operation"]["enum"][0] for p in variants}
        self.assertEqual(operations, {"game.run", "game.resume", "game.replay", "asset.import",
                                      "content.prepare", "code.build"})
        self.cancel(submit("game.run", "early", RUN))
        request = submit("game.run", "capture", RUN)
        for writer in ["a", "agent", "viewer"]:
            self.rpc("job.submit", request, writer=writer, error="capability.denied", status=4)
        self.rpc("job.submit", request, lost=True)
        self.restart("queued")
        job = self.queue(request)
        self.rpc("job.submit", {**request, "input": {**RUN, "ticks": 15}}, error="idempotency.reused", status=3)
        self.rpc("job.execute", job, lost=True)
        self.restart("committed")
        done = self.rpc("job.get", job)
        self.assertEqual(done["status"], "succeeded")
        self.assertEqual(self.rpc("job.submit", request), done)
        self.assertEqual(self.rpc("job.execute", job), done)
        self.assertEqual(self.rpc("job.cancel", {**job, "idempotency_key": "late"}), done)
        manifest_ref = {"id": done["manifest_ref"], "hash": done["manifest_hash"]}
        self.assertEqual(json.loads(self.download(manifest_ref, "inputs.json"))["input"], RUN)
        bundle = json.loads(self.download(done["artifact"], "bundle.json"))
        record = bundle["recording"]
        self.assertEqual([json.loads(t) for t in bundle["ticks_jsonl"].splitlines()], record["ticks"])
        self.assertEqual(len(record["ticks"]), RUN["ticks"])
        self.assertEqual(bundle["hashes"]["ticks_jsonl"], sha(bundle["ticks_jsonl"].encode()))
        self.assertEqual(bundle["capture_status"], "succeeded")
        self.assertEqual(bundle["manifest_hash"], done["manifest_hash"])
        image = self.download(bundle["capture"], "frame.ppm")
        sound = self.download(bundle["audio"], "sound.wav")
        self.assertTrue(image.startswith(b"P6"))
        self.assertEqual(record["capture"]["hash"], sha(image))
        self.assertEqual(record["audio_hash"], sha(sound))
        self.assertTrue(sound.startswith(b"RIFF"))
        replay = {**PROJECT, "expected_revision": 0, "content_generation": "cg-1", "recording": record}
        replay_job = self.queue(submit("game.replay", "replay", replay))
        replayed = self.rpc("job.execute", replay_job)
        other = json.loads(self.download(replayed["artifact"], "replayed.json"))
        self.assertEqual(other["recording"], record)
        self.assertEqual(other["audio"]["hash"], sha(sound))
        self.assertEqual(other["capture"]["hash"], sha(image))
        resume = {**PROJECT, "expected_revision": 0, "content_generation": "cg-1",
                  "checkpoint": bundle["summary"]["checkpoint"], "ticks": 2}
        continued = self.rpc("job.execute", self.queue(submit("game.resume", "resume", resume)))
        tail = json.loads(self.download(continued["artifact"], "tail.json"))
        self.assertEqual(tail["recording"]["start"], resume["checkpoint"])
        self.assertEqual(tail["capture_status"], "not_applicable")
        self.assertIsNone(tail["capture"])
        query = {"artifact_id": bundle["capture"]["id"], "expected_hash": sha(image)}
        for writer in ["a", "agent", "viewer"]:
            self.rpc("artifact.get", query, writer=writer, status=4, error="capability.denied")
            self.rpc("job.get", job, writer=writer, status=4, error="capability.denied")
        self.rpc("artifact.get", {**query, "expected_hash": sha(sound)}, status=1, error="artifact.hash_mismatch")
        for kind in ["artifact", "receipt"]:
            forget = {**job, "kind": kind, "idempotency_key": f"expire-{kind}"}
            self.assertEqual(self.rpc("job.expire", forget), self.rpc("job.expire", forget))
        self.restart("expired")
        self.rpc("artifact.get", query, error="artifact.expired", status=5)
        self.rpc("job.submit", request, error="outcome.unknown", status=5)
        self.assertEqual(self.rpc("job.get", job), done)
        self.assertEqual(self.download(other["capture"], "other.ppm"), image)

    def test_edit_survives_failed_preview_and_original_capture_is_stale(self):
        job = self.queue(submit("game.run", "old", RUN))
        edit = {**SCENE, "target": "project", "expected_revision": 0, "content_generation": "cg-1",
                "commands": [{"op": "entity.rename", "object": {"object_id": "root"}, "name": "Saved"}],
                "idempotency_key": "rename"}
        saved = self.rpc("edit.apply", edit)
        old = self.rpc("job.execute", job)
        self.assertEqual((old["status"], old["freshness"]), ("succeeded", "stale"))
        self.rpc("job.submit", submit("game.run", "stale", RUN), status=3, error="stale_preview")
        bad = {**RUN, "expected_revision": 1, "required": ["unavailable-feature"]}
        preview = self.queue(submit("game.run", "failed", bad, {**HEAD, "revision": 1}))
        failed = self.rpc("job.execute", preview, status=1)
        self.assertEqual((failed["status"], failed["code"]), ("failed", "capability.unsupported"))
        detail = json.loads(self.download(failed["artifact"], "error.json"))
        self.assertEqual(detail["requirement"], "unavailable-feature")
        self.restart("after-preview")
        self.assertEqual(self.rpc("edit.apply", edit), saved)
        self.assertEqual(self.rpc("job.get", preview, status=1), failed)
        self.assertEqual(self.rpc("session.snapshot", SCENE)["objects"][0]["name"], "Saved")

        # Break a real cook by removing a referenced source after preparing.
        doc = {"format": "material", "version": 2, "objects": [
            {"object_id": "root", "assets": [{"asset_id": "dye", "kind": "texture"}]}]}
        for revision, (ident, kind, data) in enumerate([
            ("dye", "texture", b"P3 1 1 255 1 2 3"), ("stone", "material", json.dumps(doc).encode())
        ]):
            source = {"asset_id": ident, "path": f"{ident}.raw", "kind": kind, "bytes": list(data),
                      "origin": {"license": "CC0", "notice": "fixture", "distribute": True}}
            self.rpc("asset.import", {**PROJECT, "expected_revision": revision, "source": source})
        pending = self.rpc("content.prepare", {**PROJECT, "expected_revision": 2})
        self.rpc("asset.remove", {**PROJECT, "expected_revision": 2, "asset_id": "dye"})
        cook = submit("content.prepare", "cook", {**PROJECT, "expected_revision": 3}, {**HEAD, "revision": 1})
        problem = self.rpc("job.execute", self.queue(cook), status=1)
        self.assertEqual((problem["status"], problem["code"]), ("failed", "scan.missing"))
        error = json.loads(self.download(problem["artifact"], "cook-error.json"))
        self.assertEqual((error["asset_id"], error["detail"]), ("stone", "dye"))
        self.restart("after-cook")
        self.rpc("content.publish", {**PROJECT, "attempt": pending["attempt"]}, status=1, error="content.attempt")
        self.assertEqual(self.rpc("content.pin", PROJECT)["content_generation"], "cg-1")
        self.assertEqual(self.rpc("edit.apply", edit), saved)
        self.assertEqual(self.rpc("job.submit", cook, status=1), problem)

    def cook_credits(self):
        source = {"id": "credits", "revision": 1,
                  "rights": {"license": "CC0", "attribution": "composer", "reviewer": "reviewer",
                             "modify": True, "distribute": True},
                  "notes": [{"id": "opening", "start": 0, "length": 96, "pitch": 69}]}
        self.rpc("audio.save", {"source": source, "expected_revision": 0, "expected_generation": 0,
                                "idempotency_key": "save"})
        self.rpc("audio.cook", {"id": "credits", "expected_revision": 1, "expected_generation": 0,
                                "idempotency_key": "cook"})

    def test_offline_audio_is_retrievable_after_restart(self):
        self.cook_credits()
        listen = {**PROJECT, "project_revision": 0, "content_generation": "cg-1", "generation": 1,
                  "id": "credits", "expected_revision": 1, "event": {"id": 1, "name": "credits"},
                  "idempotency_key": "listen"}
        self.rpc("audio.audition", listen, lost=True)
        self.restart("audio")
        report = self.rpc("audio.audition", listen)
        job = report["job"]
        self.assertEqual(self.rpc("job.get", {"job_id": job["job_id"]}), job)
        wav = self.download(job["artifact"], "credits.wav")
        with wave.open(io.BytesIO(wav), "rb") as audio:
            self.assertEqual((audio.getframerate(), audio.getnchannels(), audio.getsampwidth()), (48000, 1, 2))
            self.assertEqual(audio.getnframes(), 24000)
            self.assertTrue(any(audio.readframes(24000)))

    def test_queued_music_keeps_original_generation_and_enforces_revocation(self):
        self.cook_credits()
        event = "level.one.complete"
        self.rpc("audio.bind", {"id": "credits", "expected_revision": 1, "expected_generation": 1,
                                "event": event, "expected_binding_revision": 0, "idempotency_key": "bind"})
        linked = self.rpc("audio.link", {**PROJECT, "event": event, "expected_binding_revision": 1,
                                        "expected_content_revision": 0, "idempotency_key": "link"})

        def publish(revision):
            ticket = self.rpc("content.prepare", {**PROJECT, "expected_revision": revision})
            return self.rpc("content.publish", {**PROJECT, "attempt": ticket["attempt"]})

        pin = publish(linked["content_revision"])
        head = {**HEAD, "content_generation": pin["content_generation"]}
        listen = {**PROJECT, "project_revision": 0, "content_generation": pin["content_generation"],
                  "generation": 1, "id": "credits", "expected_revision": 1,
                  "event": {"id": 1, "name": "credits"}, "idempotency_key": "listen"}
        audition = self.rpc("audio.audition", listen)["job"]["artifact"]
        dry = self.download(audition, "credits.wav")
        run = {**RUN, "ticks": 90, "capture": False, "content_generation": pin["content_generation"],
               "inputs": [*RUN["inputs"], {"tick": 60, "action": "right", "pressed": False},
                          {"tick": 60, "action": "interact", "pressed": True}]}
        job = self.queue(submit("game.run", "music", run, head))
        self.rpc("job.cancel", {**job, "idempotency_key": "cancel"}, writer="agent", status=4,
                 error="capability.denied")
        queued = self.rpc("job.get", job)
        self.assertTrue(queued["cancellable"])
        self.assertEqual(queued["progress"], {"completed": 0, "total": 90, "unit": "ticks"})

        removed = self.rpc("asset.remove", {**PROJECT, "asset_id": linked["scene_asset"],
                                            "expected_revision": pin["revision"]})
        latest = publish(removed["revision"])
        self.assertNotEqual(pin["content_generation"], latest["content_generation"])
        done = self.rpc("job.execute", job)
        self.assertEqual((done["status"], done["freshness"]), ("succeeded", "stale"))
        self.assertFalse(done["cancellable"])
        self.assertEqual(done["progress"], {"completed": 90, "total": 90, "unit": "ticks"})
        bundle = json.loads(self.download(done["artifact"], "music.json"))
        manifest = bundle["recording"]["manifest"]
        self.assertEqual(manifest["bindings"][0]["product_hash"], linked["product_hash"])
        sound = self.download(bundle["audio"], "music.wav")
        self.assertEqual(sha(sound), bundle["recording"]["audio_hash"])
        with wave.open(io.BytesIO(sound), "rb") as wav, wave.open(io.BytesIO(dry), "rb") as expected:
            wav.setpos(60 * 800)
            self.assertEqual(wav.readframes(30 * 800), expected.readframes(30 * 800))

        revisions = {k: manifest[k] for k in ("source_revision", "backend_revision", "build_revision")}
        replay = {**job, **revisions, "expected_hash": done["artifact"]["hash"], "idempotency_key": "replay"}
        pending = self.rpc("job.replay", replay)
        self.assertEqual(pending["progress"], queued["progress"])
        self.rpc("asset.revoke", {**PROJECT, "asset_id": "credits", "expected_revision": latest["revision"]})
        self.restart("revoked")
        for ref in [done["artifact"], bundle["audio"], audition]:
            self.rpc("artifact.get", {"artifact_id": ref["id"], "expected_hash": ref["hash"],
                                      "offset": 0, "length": 32}, status=1, error="asset.rights")
        self.rpc("job.replay", {**replay, "idempotency_key": "denied"}, status=1, error="asset.rights")
        denied = self.rpc("job.execute", {"job_id": pending["job_id"]}, status=1)
        self.assertEqual((denied["status"], denied["code"]), ("failed", "asset.rights"))
        self.assertEqual(self.rpc("job.get", job), done)

    def test_import_build_and_export(self):
        project = self.rpc("project.create", {**PROJECT, "idempotency_key": "create"})
        scene = {"format": "scene", "version": 2, "objects": [{"object_id": "root"}]}
        asset = {"asset_id": "scene-main", "kind": "scene", "path": "main.scene",
                 "bytes": list(json.dumps(scene).encode()),
                 "origin": {"license": "CC0", "notice": "fixture", "distribute": True}}
        params = {**PROJECT, "source": asset, "expected_revision": 0}
        self.cancel(submit("asset.import", "skip-import", params))
        self.assertEqual(self.rpc("content.pin", PROJECT)["revision"], 0)
        request = submit("asset.import", "import", params)
        job = self.queue(request)
        self.rpc("job.execute", job, lost=True)
        self.restart("imported")
        imported = self.rpc("job.submit", request)
        self.assertEqual(self.rpc("job.execute", job), imported)
        self.assertEqual(self.rpc("job.cancel", {**job, "idempotency_key": "late-import"}), imported)
        self.assertEqual(imported["status"], "succeeded")
        self.assertEqual(json.loads(self.download(imported["artifact"], "asset.json"))["source"]["bytes"],
                         asset["bytes"])
        self.assertEqual(self.rpc("content.pin", PROJECT)["revision"], 1)
        cook = {**PROJECT, "expected_revision": 1, "clean": True}
        self.cancel(submit("content.prepare", "skip-prepare", cook))
        prepared = self.rpc("job.execute", self.queue(submit("content.prepare", "prepare", cook)))
        ticket = json.loads(self.download(prepared["artifact"], "ticket.json"))
        pin = self.rpc("content.publish", {**PROJECT, "attempt": ticket["attempt"]})
        self.assertEqual(self.rpc("job.submit", request)["freshness"], "stale")
        snapshot = self.rpc("session.snapshot", SCENE)
        head = {**PROJECT, "revision": snapshot["revision"], "content_generation": pin["content_generation"]}
        code = {**PROJECT, "expected_revision": project["project_revision"],
                "content_generation": pin["content_generation"]}
        build = {**code, "source_digest": project["source_digest"], "profile": "release"}
        self.cancel(submit("code.build", "skip-build", {**build, "idempotency_key": "skip-build"}, head))
        compile_job = self.queue(submit("code.build", "build", {**build, "idempotency_key": "build"}, head))
        completed = self.rpc("job.execute", compile_job)
        self.assertEqual(completed["status"], "succeeded")
        result = json.loads(self.download(completed["artifact"], "build.json"))
        self.rpc("code.restart", {**code, "build_digest": result["build_digest"], "idempotency_key": "restart"})
        package = {**head, "build_digest": result["build_digest"], "project_snapshot": pin["project_snapshot"],
                   "roots": ["scene-main"], "current_only": True, "idempotency_key": "export"}
        running = self.rpc("export.prepare", package)
        export = {"job_id": running["job_id"]}
        self.assertEqual(self.rpc("job.get", export)["status"], "running")
        self.rpc("export.publish", export, lost=True)
        self.restart("exported")
        published = self.rpc("export.prepare", package)
        done = self.rpc("job.get", export)
        self.assertEqual((done["status"], done["artifact"]), ("succeeded", published["artifact"]))
        manifest = self.download(done["artifact"], "manifest.json")
        self.assertEqual(json.loads(manifest), published["manifest"])
        self.assertEqual(manifest, (self.packages / published["package_hash"] / "manifest.json").read_bytes())

    def test_external_journal_wins_over_late_cancel(self):
        project = self.rpc("project.create", {**PROJECT, "idempotency_key": "create"})
        build = {**PROJECT, "expected_revision": project["project_revision"], "source_digest": project["source_digest"],
                 "profile": "development", "content_generation": "cg-1", "idempotency_key": "compile"}
        request = submit("code.build", "compile", build)
        job = self.queue(request)
        # Commit to the real compiler journal while the project still holds
        # the queued receipt, as after a crash between these two commits.
        candidate = self.rpc("code.build", build)
        self.restart("compiled")
        done = self.rpc("job.cancel", {**job, "idempotency_key": "late"})
        self.assertEqual(done["status"], "succeeded")
        self.assertEqual(json.loads(self.download(done["artifact"], "candidate.json")), candidate)
        self.assertEqual(self.rpc("job.execute", job), done)
        self.assertEqual(self.rpc("job.submit", request), done)
        self.restart("acknowledged")
        self.assertEqual(self.rpc("job.get", job), done)

    def test_replay_retained_bundle_without_uploading_inputs(self):
        source = self.queue(submit("game.run", "original", RUN))
        finished = self.rpc("job.execute", source)
        bundle = json.loads(self.download(finished["artifact"], "original.json"))
        manifest = bundle["recording"]["manifest"]
        revisions = {k: manifest[k] for k in ["source_revision", "backend_revision", "build_revision"]}
        ref = {**source, **revisions, "expected_hash": finished["artifact"]["hash"]}
        request = {**ref, "idempotency_key": "retained"}
        self.assertLess(len(json.dumps(request)), 1024)
        self.rpc("job.replay", request, writer="agent", status=4, error="capability.denied")
        self.rpc("job.replay", {**request, "expected_hash": sha(b"wrong")}, status=1, error="artifact.hash_mismatch")
        for name in revisions:
            self.rpc("job.replay", {**request, name: "wrong"}, status=5, error="input.unavailable")
        self.rpc("job.replay", request, lost=True)
        self.restart("queued")
        accepted = self.rpc("job.replay", request)
        self.assertEqual((accepted["status"], accepted["operation"]), ("queued", "job.replay"))
        self.rpc("job.replay", {**request, "source_revision": "changed"}, status=3, error="idempotency.reused")
        edit = {**SCENE, "target": "project", "expected_revision": 0, "content_generation": "cg-1",
                "commands": [{"op": "entity.rename", "object": {"object_id": "root"}, "name": "Changed"}],
                "idempotency_key": "move"}
        self.rpc("edit.apply", edit)
        done = self.rpc("job.execute", {"job_id": accepted["job_id"]})
        self.assertEqual((done["status"], done["freshness"]), ("succeeded", "stale"))
        rerun = json.loads(self.download(done["artifact"], "verified.json"))
        self.assertEqual(rerun["recording"], bundle["recording"])
        for part in ["capture", "audio"]:
            self.assertEqual(rerun[part]["hash"], bundle[part]["hash"])
        queued = self.rpc("job.replay", {**ref, "idempotency_key": "pending"})
        self.rpc("job.expire", {**source, "idempotency_key": "evict", "kind": "artifact"})
        self.restart("expired")
        self.assertEqual(self.rpc("job.replay", request), done)
        incomplete = self.rpc("job.execute", {"job_id": queued["job_id"]}, status=5)
        self.assertEqual((incomplete["status"], incomplete["code"]), ("incomplete", "artifact.expired"))
        self.assertIsNone(incomplete["artifact"])
        self.rpc("job.replay", {**ref, "idempotency_key": "new"}, status=5, error="artifact.expired")


if __name__ == "__main__":
    unittest.main()
