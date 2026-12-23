"""Exercise the release CLI, server, project database and offline audio artifacts."""

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import select
import struct
import subprocess
import tempfile
import unittest
import wave


BUILD = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))
PROJECT = {"project_id": "p-demo"}
RIGHTS = dict(license="CC0", attribution="Ichor test recording", reviewer="owner",
              modify=True, distribute=True)


def pin(cue, revision, generation, key, **fields):
    return dict(id=cue, expected_revision=revision, expected_generation=generation,
                idempotency_key=key, **fields)


def recording(peak):
    data = io.BytesIO()
    with wave.open(data, "wb") as stream:
        stream.setparams((1, 2, 48000, 4, "NONE", "not compressed"))
        stream.writeframes(struct.pack("<4h", peak, 0, -100, 0))
    return base64.b64encode(data.getvalue()).decode("ascii")


class Audio(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="audio-", dir="/tmp")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.start("first")

    def start(self, name):
        self.session = self.root / name
        self.server = subprocess.Popen(
            [BUILD / "ichord", "--project", self.root / "project.db", "--session", self.session,
             "--trusted-source", self.root / "source", "--export-root", self.root / "packages"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 20)[0], "startup timeout")
        if self.server.stdout.readline() != b"ready\n":
            self.fail(f"server exited before startup with status {self.server.wait(timeout=10)}")

    def reap(self, server):
        if server.poll() is None:
            server.kill()
        server.communicate(timeout=10)

    def restart(self):
        self.assertIs(self.call("server.stop", {}), True)
        self.assertEqual(self.server.wait(timeout=10), 0)
        self.start("second")

    def call(self, method, params, *, writer="owner", error=None):
        response = subprocess.run(
            [BUILD / "ichor", "--endpoint", self.session / f"{writer}.grant",
             "--json", method, json.dumps(params, separators=(",", ":"))],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=180,
        )
        self.assertTrue(response.stdout, (method, response.returncode, response.stderr[:200]))
        document = json.loads(response.stdout)
        self.assertEqual(document["operation"], method)
        if error:
            self.assertNotEqual(response.returncode, 0, method)
            self.assertEqual(document["error"]["data"]["code"], error, method)
            self.assertNotIn("result", document)
            return
        self.assertEqual(response.returncode, 0, (method, document.get("error")))
        return document["result"]

    def create(self, cue):
        source = dict(id=cue, revision=1, rights=RIGHTS)
        result = self.call("audio.save", dict(source=source, expected_revision=0,
                           expected_generation=0, idempotency_key=f"new-{cue}"))
        self.assertEqual((result["revision"], result["generation"]), (1, 0))

    def cook(self, cue, revision, previous=0):
        result = self.call("audio.cook", pin(cue, revision, previous, f"publish-{cue}-{revision}"))
        self.assertEqual((result["published_revision"], result["generation"]), (revision, revision))
        return result["product_hash"]

    def bind(self, cue, revision, event, previous=0):
        result = self.call("audio.bind", pin(cue, revision, revision, f"assign-{event}-{revision}",
                           event=event, expected_binding_revision=previous))
        self.assertEqual(result["active_revision"], previous)
        self.assertEqual(result["revision"], previous + 1)
        return result["saved"]

    def activate(self, event, previous=0):
        result = self.call("audio.activate", dict(event=event, expected_binding_revision=previous + 1,
                           expected_active_revision=previous, idempotency_key=f"live-{event}-{previous}"))
        self.assertEqual(result["active"], result["saved"])
        self.assertEqual(result["active_revision"], previous + 1)

    def listen(self, cue, revision, key, *, events=None, binding=0):
        request = dict(id=cue, generation=revision, expected_revision=revision, idempotency_key=key,
                       project_revision=0, content_generation="cg-1", **PROJECT)
        if events is None:
            report = self.call("audio.audition", dict(request, event=dict(name=cue, id=1)))
        else:
            report = self.call("audio.sequence", dict(request, events=events, binding_revision=binding))
        return self.samples(report), report

    def samples(self, report):
        self.assertTrue(report["current"])
        self.assertEqual(report["job"]["status"], "succeeded")
        artifact = report["job"]["artifact"]
        download = self.call("artifact.get", dict(artifact_id=artifact["id"], expected_hash=artifact["hash"]))
        self.assertEqual(download["media_type"], "audio/wav")
        data = base64.b64decode(download["data_base64"], validate=True)
        with wave.open(io.BytesIO(data), "rb") as audio:
            self.assertEqual(audio.getparams()[:3], (1, 2, 48000))
            count = audio.getnframes()
            samples = struct.unpack(f"<{count}h", audio.readframes(count))
        self.assertEqual(report["peak"], max(map(abs, samples)))
        return samples

    def test_authored_victory_trial(self):
        project = self.call("project.create", dict(PROJECT, template="shooter", idempotency_key="ridge"))
        event = "level.two.complete"
        original = dict(id="theme", revision=1, rights=RIGHTS,
                        notes=[dict(id="ending", start=0, length=12, pitch=72)])
        self.call("audio.save", dict(source=original, expected_revision=0, expected_generation=0,
                                     idempotency_key="theme"))
        self.cook("theme", 1)
        self.bind("theme", 1, event)
        linked = self.call("audio.link", dict(PROJECT, event=event, expected_binding_revision=1,
                           expected_content_revision=self.call("content.pin", PROJECT)["revision"],
                           idempotency_key="link"))
        ticket = self.call("content.prepare", dict(PROJECT, expected_revision=linked["content_revision"]))
        generation = self.call("content.publish", dict(PROJECT, attempt=ticket["attempt"]))["content_generation"]
        code = dict(PROJECT, expected_revision=project["project_revision"], content_generation=generation)
        build = self.call("code.build", dict(code, profile="development", source_digest=project["source_digest"],
                                            idempotency_key="build"))
        self.call("code.restart", dict(code, build_digest=build["build_digest"], idempotency_key="restart"))
        scene = self.call("session.snapshot", dict(PROJECT, target="project", scene_id="scene-main"))
        world = self.call("session.snapshot", dict(target="world", world_id="play"))
        run = self.call("run.start_authored", dict(PROJECT, target="run", scene_id="scene-main", object_id="root",
                        build_digest=build["build_digest"], expected_revision=scene["revision"],
                        session_incarnation=world["observation"]["session_incarnation"],
                        content_generation=generation, idempotency_key="open"))

        def at(snapshot):
            return dict(target="run", world_id=snapshot["world_id"], expected_revision=snapshot["revision"],
                        expected_observation=snapshot["observation"], content_generation=generation)

        played = self.call("run.play", dict(at(run), idempotency_key="win", actions=[4, 0, -3, -3, -3, 1, 1, 9, 4, 0]))
        trace = self.call("run.recording", at(played))
        events = played["authored"]["game"]["events"]
        self.assertEqual([item["name"] for item in events], ["hit", "damage", "victory"])
        alternate = self.call("audio.read", dict(id="theme"))["source"]
        alternate["id"] = "ending-b"
        alternate["notes"][0]["pitch"] = 79
        draft = self.call("audio.draft.save", dict(draft_id="fork", expected_draft_revision=0, source=alternate,
                          event=event, expected_binding_revision=1, idempotency_key="fork"))
        pin = dict(PROJECT, project_revision=scene["revision"], content_generation=generation,
                   draft_id="fork", expected_draft_revision=1, source_hash=draft["source_hash"])
        occurrence = dict(run_id="authored-v2:" + trace["sha256"], domain="authored", phase="tick",
                          tick=played["tick"], emitter=events[2]["source"], ordinal=3)
        request = dict(pin, occurrence=occurrence)
        self.call("audio.draft.trial", request, error="reference.missing")
        self.call("run.replay", dict(at(played), sha256=trace["sha256"], event_tick=played["tick"],
                                     idempotency_key="verify"))
        self.call("audio.draft.trial", dict(pin, occurrence=dict(occurrence, ordinal=2)), error="reference.missing")
        result = self.call("audio.draft.trial", request)
        self.assertEqual(result["occurrence"], occurrence)
        self.assertEqual(result["intent"]["event"]["name"], event)
        self.assertEqual(result["intent"]["start"], played["tick"] * 800)
        samples = self.samples(self.call("audio.draft.audition", dict(pin, idempotency_key="dry")))
        with wave.open(io.BytesIO(base64.b64decode(result["wav_base64"], validate=True)), "rb") as wav:
            self.assertEqual(wav.readframes(wav.getnframes()), struct.pack(f"<{len(samples)}h", *samples))
        self.assertEqual(self.call("audio.binding", dict(event=event))["saved"]["cue"], "theme")
        self.call("audio.read", dict(id="ending-b"), error="audio.missing")
        saved = self.call("run.record", dict(at(played), name="Victory", idempotency_key="keep"))
        self.call("run.close", dict(at(played), idempotency_key="close"))
        self.call("audio.draft.trial", request, error="reference.missing")
        read = dict(PROJECT, recording_id=saved["recording_id"])
        self.call("run.replay_recording", dict(read, event_tick=played["tick"]))
        self.assertEqual(self.call("audio.draft.trial", request), result)
        self.call("run.discard_recording", dict(read, idempotency_key="discard"))
        self.call("audio.draft.trial", request, error="reference.missing")

    def test_private_draft_forks_one_level_with_reversible_selection(self):
        first, second = "level.one.complete", "level.two.complete"
        original = dict(id="theme", revision=1, rights=RIGHTS, notes=[
            dict(id="opening", start=0, length=12, pitch=69),
            dict(id="ending", start=12, length=12, pitch=72),
        ])
        self.call("audio.save", dict(source=original, expected_revision=0, expected_generation=0,
                                    idempotency_key="theme"))
        self.cook("theme", 1)
        for event in (first, second):
            self.bind("theme", 1, event)
            self.activate(event)
        old, _ = self.listen("theme", 1, "original")
        source = self.call("audio.read", dict(id="theme"))["source"]
        source["id"] = "alternate"
        source["notes"][1]["pitch"] = 77
        draft = dict(draft_id="proposal", expected_draft_revision=0, expected_binding_revision=1,
                     event=first, source=source, idempotency_key="draft")
        info = self.call("audio.draft.save", draft)
        self.call("audio.draft.read", {"draft_id": "proposal"}, writer="b", error="draft.missing")
        self.call("audio.read", dict(id="alternate"), error="audio.missing")
        self.assertEqual(self.call("audio.binding", dict(event=first))["revision"], 1)
        trial = dict(draft_id="proposal", expected_draft_revision=1, source_hash=info["source_hash"],
                     idempotency_key="listen-draft", project_revision=0, content_generation="cg-1", **PROJECT)
        private = self.samples(self.call("audio.draft.audition", trial))
        self.assertEqual(old[:3000], private[:3000])
        self.assertNotEqual(old[3000:], private[3000:])
        game = self.call("game.run", dict(**PROJECT, expected_revision=0, content_generation="cg-1",
                         genre="roguelike", seed=101, ticks=60, inputs=[
                             dict(tick=1, action="right", pressed=True),
                             dict(tick=60, action="interact", pressed=True),
                         ]))
        events = game["recording"]["ticks"][-1]["events"]
        victory = next(event for event in events if event["name"] == "victory")
        occurrence = dict(run_id=game["run_id"], tick=victory["tick"], emitter=victory["emitter"],
                          ordinal=victory["sequence"], phase=victory["phase"], domain="gameplay")
        moment = dict(trial, occurrence=occurrence)
        del moment["idempotency_key"]
        result = self.call("audio.draft.trial", moment)
        self.assertEqual(result["occurrence"], occurrence)
        self.assertEqual(result["intent"]["event"]["id"], victory["id"])
        self.assertEqual(result["intent"]["event"]["name"], first)
        self.assertEqual(result["intent"]["start"], victory["tick"] * 800)
        data = base64.b64decode(result["wav_base64"], validate=True)
        self.assertEqual(result["audio_hash"], "sha256:" + hashlib.sha256(data).hexdigest())
        with wave.open(io.BytesIO(data), "rb") as audio:
            self.assertEqual(audio.readframes(audio.getnframes()), struct.pack(f"<{len(private)}h", *private))
        other = next(event for event in events if event["name"] == "footstep")
        missed = dict(occurrence, tick=other["tick"], phase=other["phase"],
                      emitter=other["emitter"], ordinal=other["sequence"])
        self.call("audio.draft.trial", dict(moment, occurrence=missed), error="draft.event")
        self.call("audio.draft.trial", dict(moment, occurrence=dict(occurrence, ordinal=900)), error="reference.missing")
        self.assertEqual(self.call("audio.binding", dict(event=first))["revision"], 1)
        self.call("audio.draft.discard", dict(draft_id="proposal", expected_draft_revision=1,
                                               idempotency_key="discard"))
        self.call("audio.draft.trial", moment, error="draft.closed")
        self.assertFalse(self.call("audio.draft.audition", trial)["current"])
        self.call("audio.read", dict(id="alternate"), error="audio.missing")
        draft.update(draft_id="accepted", idempotency_key="replacement")
        self.call("audio.draft.save", draft)
        source["notes"][1]["pitch"] = 79
        draft.update(expected_draft_revision=1, idempotency_key="adjust")
        latest = self.call("audio.draft.save", draft)
        self.restart()
        self.assertEqual(self.call("audio.draft.read", {"draft_id": "accepted"})["source"], source)
        self.call("audio.draft.trial", dict(moment, draft_id="accepted", expected_draft_revision=2,
                                             source_hash=latest["source_hash"]), error="reference.missing")
        accept = dict(draft_id="accepted", source_hash=info["source_hash"],
                      expected_draft_revision=1, idempotency_key="accept")
        self.call("audio.draft.accept", accept, error="draft.stale")
        accept.update(expected_draft_revision=2, source_hash=latest["source_hash"])
        change = self.call("audio.draft.accept", accept)
        self.assertEqual(self.call("audio.draft.accept", accept), change)
        self.assertEqual(change["source"]["generation"], 0)
        self.assertEqual(change["binding"]["saved"]["cue"], "alternate")
        self.assertEqual(change["binding"]["active"]["cue"], "theme")
        self.call("audio.activate", dict(event=first, expected_active_revision=1,
                  expected_binding_revision=2, idempotency_key="too-early"), error="binding.stale")
        undo = dict(transaction_id=change["transaction_id"], expected_binding_revision=2, idempotency_key="undo")
        self.call("audio.undo", undo, writer="b", error="draft.missing")
        self.assertTrue(self.call("audio.undo", undo)["undone"])
        self.call("audio.read", dict(id="alternate"), error="audio.missing")
        redo = self.call("audio.redo", dict(undo, expected_binding_revision=3, idempotency_key="redo"))
        self.assertEqual((redo["source"]["revision"], redo["binding"]["revision"]), (2, 4))
        self.call("audio.cook", pin("alternate", 1, 0, "late"), error="audio.stale")
        self.cook("alternate", 2)
        revised, _ = self.listen("alternate", 2, "new-theme")
        self.assertEqual(revised[:3000], old[:3000])
        self.assertNotEqual(revised[3000:], old[3000:])
        event = [dict(id=6, name=first)]
        self.assertEqual(self.listen("theme", 1, "before", events=event, binding=1)[0], old)
        self.call("audio.activate", dict(event=first, expected_binding_revision=4,
                  expected_active_revision=1, idempotency_key="switch"))
        self.assertEqual(self.listen("alternate", 2, "after", events=event, binding=4)[0], revised)
        self.assertEqual(self.listen("theme", 1, "other", events=[dict(id=7, name=second)], binding=1)[0], old)
        result = self.call("audio.undo", dict(undo, expected_binding_revision=4, idempotency_key="undo-live"))
        self.assertEqual(result["binding"]["active"]["cue"], "alternate")
        self.assertEqual(result["binding"]["saved"]["cue"], "theme")
        self.assertEqual(self.listen("alternate", 2, "leased", events=event, binding=4)[0], revised)

    def test_music_edit_and_per_level_adoption(self):
        cue = "credits"
        self.create(cue)
        self.call("audio.cook", pin(cue, 1, 0, "empty"), error="source.invalid")
        opening = dict(id="opening", start=0, length=96, pitch=69)
        ending = dict(id="ending", start=96, length=96, pitch=72)
        write = pin(cue, 1, 0, "write", notes=[opening, ending])
        receipt = self.call("audio.edit", write, writer="a")
        self.assertEqual(receipt["revision"], 2)
        self.call("audio.edit", write, writer="b", error="audio.stale")
        self.call("audio.edit", dict(write, tempo=90), writer="a", error="idempotency.reused")
        self.call("audio.cook", pin(cue, 2, 0, "forbidden"), writer="a", error="capability.denied")
        old_hash = self.cook(cue, 2)
        old, _ = self.listen(cue, 2, "original")
        self.assertEqual(len(old), 48000)
        first, second = "level.one.complete", "level.two.complete"
        for event in (first, second):
            self.assertEqual(self.bind(cue, 2, event)["product_hash"], old_hash)
            self.activate(event)
        self.restart()
        self.assertEqual(self.call("audio.edit", write, writer="a"), receipt)
        self.call("audio.edit", pin(cue, 2, 2, "rewrite", notes=[dict(ending, pitch=76)]))
        self.call("audio.edit", pin(cue, 2, 2, "drag", remove=["opening"]), writer="b", error="audio.stale")
        saved = self.call("audio.read", dict(id=cue))
        self.assertEqual((saved["head_revision"], saved["published_revision"]), (3, 2))
        previous = self.call("audio.read", dict(id=cue, revision=2))
        self.assertEqual(previous["source"]["notes"][0], saved["source"]["notes"][0])
        self.assertEqual(previous["source"]["notes"][1]["pitch"], 72)
        new_hash = self.cook(cue, 3, 2)
        self.assertNotEqual(new_hash, old_hash)
        revised, _ = self.listen(cue, 3, "revision")
        self.assertEqual(old[:24000], revised[:24000])
        self.assertNotEqual(old[24000:], revised[24000:])
        self.bind(cue, 3, first, previous=1)
        event = [dict(id=5, name=first)]
        self.assertEqual(self.listen(cue, 2, "pending", events=event, binding=1)[0], old)
        self.activate(first, previous=1)
        played, report = self.listen(cue, 3, "play", events=event, binding=2)
        self.assertEqual(played, revised)
        self.assertEqual(report["intents"][0]["product_hash"], new_hash)
        second_play, _ = self.listen(cue, 2, "other", events=[dict(id=6, name=second)], binding=1)
        self.assertEqual(second_play, old)
        self.assertEqual(self.call("audio.binding", dict(event=second))["active"]["revision"], 2)

    def adopt(self, cue, revision, take, peak):
        params = pin(cue, revision, 0, f"prepare-{take}", take_id=take, origin=f"stems/{take}.wav",
                     wav_base64=recording(peak), rights=dict(RIGHTS, attribution=f"recordist {take}"))
        prepared = self.call("audio.prepare", params)
        self.assertEqual(prepared["frames"], 4)
        approval = pin(cue, revision, 0, f"adopt-{take}", candidate_id=prepared["candidate_id"],
                       digest=prepared["digest"])
        self.call("audio.adopt", approval, writer="b", error="candidate.closed")
        self.call("audio.adopt", dict(approval, digest="wrong"), error="candidate.review")
        done = self.call("audio.adopt", approval)
        self.assertEqual(done["revision"], revision + 1)
        self.assertEqual(self.call("audio.adopt", approval), done)

    def test_stems_rights_cancellation_and_package_link(self):
        cue = "door.open"
        self.create(cue)
        params = pin(cue, 1, 0, "inspect", take_id="motor", origin="stems/a.wav", rights=RIGHTS)
        self.call("audio.prepare", dict(params, wav_base64="YQ=="), error="wav.invalid")
        self.call("audio.prepare", dict(params, wav_base64=recording(2), rights=dict(RIGHTS, modify=False)),
                  error="rights.unresolved")
        sweep = dict(wave="triangle", hz_start=100, hz_end=440, frames=2400, attack=12, release=30)
        pending = self.call("audio.prepare", pin(cue, 1, 0, "synth", take_id="alt", rights=RIGHTS, sweep=sweep))
        cancel = pin(cue, 1, 0, "reject", candidate_id=pending["candidate_id"])
        self.assertEqual(self.call("audio.cancel", cancel)["revision"], 1)
        self.call("audio.adopt", dict(cancel, digest=pending["digest"], idempotency_key="late"),
                  error="candidate.closed")
        self.adopt(cue, 1, "latch", 12345)
        self.adopt(cue, 2, "motor", 10000)
        click = dict(id="click", take="latch")
        motor = dict(id="sweep", take="motor", offset=1920, gain_db=-3, fade_out=2)
        self.call("audio.edit", pin(cue, 3, 0, "place", layers=[click, motor]))
        cooked = self.cook(cue, 4)
        self.restart()
        saved = self.call("audio.read", dict(id=cue))["source"]
        self.assertEqual([take["adopted_by"] for take in saved["takes"]], ["owner", "owner"])
        self.assertEqual(saved["takes"][1]["wav_base64"], recording(10000))
        self.call("audio.edit", pin(cue, 4, 4, "absent", layers=[dict(motor, take="missing")]), error="take.missing")
        self.assertEqual(self.call("audio.read", dict(id=cue))["product_hash"], cooked)
        wav, _ = self.listen(cue, 4, "door")
        self.assertEqual((wav[0], wav[1919], wav[1920:]), (12345, 0, (7079, 0, -35, 0)))
        event = "gate.opened"
        binding = self.bind(cue, 4, event)
        self.activate(event)
        play, _ = self.listen(cue, 4, "gate", events=[dict(id=2, name=event)], binding=1)
        self.assertEqual(play, wav)
        head = self.call("content.pin", PROJECT)
        request = dict(PROJECT, event=event, expected_binding_revision=1, idempotency_key="attach",
                       expected_content_revision=head["revision"])
        self.call("audio.link", dict(request, expected_content_revision=head["revision"] + 1),
                  error="content.revision")
        linked = self.call("audio.link", request)
        self.assertEqual(linked, self.call("audio.link", request))
        self.assertEqual(linked["product_hash"], cooked)
        root = dict(format="scene", version=2, objects=[dict(object_id="level",
                    assets=[dict(asset_id=linked["scene_asset"], kind="scene")])])
        source = dict(asset_id="scene-main", kind="scene", path="main.scene",
                      bytes=list(json.dumps(root).encode()),
                      origin=dict(license="CC0", notice="Ichor test", distribute=True))
        self.call("asset.import", dict(PROJECT, source=source, expected_revision=linked["content_revision"]))
        ticket = self.call("content.prepare", dict(PROJECT, expected_revision=linked["content_revision"] + 1))
        status = self.call("content.publish", dict(PROJECT, attempt=ticket["attempt"]))
        def resolve(asset, kind):
            result = self.call("content.resolve", dict(PROJECT, content_generation=status["content_generation"],
                                                       asset_id=asset, kind=kind))
            return json.loads(bytes(result["data"]))
        scene = resolve(linked["scene_asset"], "scene")
        fields = {field["id"]: field for field in scene["objects"][0]["fields"]}
        self.assertEqual(fields[100]["name"], "audio.binding")
        self.assertEqual(fields[100]["value"], binding)
        product = resolve(cue, "cue")
        self.assertEqual(product["product_hash"], cooked)
        self.assertEqual({item["attribution"] for item in product["notices"]},
                         {RIGHTS["attribution"], "recordist latch", "recordist motor"})
        self.assertNotIn("takes", product)
        self.assertNotIn("recipe", product)
        self.verify_release_package(status, linked, product)

    def verify_release_package(self, status, linked, product):
        project = self.call("project.create", dict(PROJECT, idempotency_key="project"))
        code = dict(PROJECT, expected_revision=project["project_revision"],
                    content_generation=status["content_generation"])
        build = self.call("code.build", dict(code, profile="release", source_digest=project["source_digest"],
                                            idempotency_key="build"))
        self.call("code.restart", dict(code, build_digest=build["build_digest"], idempotency_key="restart"))
        scene = self.call("session.snapshot", dict(PROJECT, target="project", scene_id="scene-main"))
        request = dict(PROJECT, revision=scene["revision"], roots=["scene-main"],
                       build_digest=build["build_digest"], current_only=True, idempotency_key="release",
                       content_generation=status["content_generation"], project_snapshot=status["project_snapshot"])
        job = self.call("export.prepare", request)
        published = self.call("export.publish", dict(job_id=job["job_id"]))
        self.assertEqual(published["status"], "succeeded")
        package = self.root / "packages" / published["package_hash"]
        self.assertEqual(hashlib.sha256((package / "manifest.json").read_bytes()).hexdigest(),
                         published["package_hash"])
        bundle = json.loads((package / "content.json").read_bytes())
        products = {asset["asset_id"]: asset for asset in bundle["products"]}
        self.assertEqual(set(products), {"scene-main", linked["scene_asset"], linked["id"]})
        self.assertEqual(json.loads(bytes(products[linked["id"]]["data"])), product)
        notices = (package / "NOTICE.txt").read_text()
        self.assertIn("recordist latch", notices)
        self.assertIn("recordist motor", notices)
        pending = self.call("export.prepare", dict(request, idempotency_key="pending"))
        self.call("audio.edit", pin(linked["id"], 4, 4, "replace-song", tempo=90))
        self.call("export.publish", dict(job_id=pending["job_id"]), error="stale_preview")
        self.call("export.prepare", dict(request, idempotency_key="new-release"), error="stale_preview")
        original = self.call("export.get", dict(job_id=job["job_id"]))
        self.assertEqual((original["status"], original["freshness"]), ("succeeded", "stale"))

    def footsteps(self):
        cue = "walk.step"
        self.create(cue)
        layers = []
        for index, take in enumerate(("stone-a", "stone-b", "wood-a", "wood-b")):
            self.adopt(cue, index + 1, take, 1000 + index)
            layers.append(dict(id=take, take=take, surface=take.split("-")[0]))
        self.call("audio.edit", pin(cue, 5, 0, "choose", layers=layers, fallback="stone-a"))
        self.cook(cue, 6)
        return cue

    def test_surface_sequences_have_isolated_history(self):
        cue = self.footsteps()
        events = [dict(id=i + 1, tick=i, name=cue, surface=surface, emitter=2 if i == 2 else 1, seed=42)
                  for i, surface in enumerate(("stone", "stone", "stone", "wood", "wood", "unknown"))]
        dry, report = self.listen(cue, 6, "preview", events=events)
        choices = [item["selected"] for item in report["intents"]]
        self.assertEqual(set(choices[:2]), {"stone-a", "stone-b"})
        self.assertEqual(choices[2], choices[0])
        self.assertEqual(set(choices[3:5]), {"wood-a", "wood-b"})
        self.assertTrue(report["intents"][-1]["fallback"])
        self.assertEqual(choices[-1], "stone-a")
        self.bind(cue, 6, "player.step")
        self.activate("player.step")
        played, game = self.listen(cue, 6, "steps", events=[dict(e, name="player.step") for e in events], binding=1)
        self.assertEqual(played, dry)
        self.assertEqual([item["selected"] for item in game["intents"]], choices)

    def test_authored_steps_and_installed_history(self):
        self.call("project.create", dict(PROJECT, template="2d", idempotency_key="new"))
        example = Path(__file__).resolve().parents[2] / "docs/examples/footsteps.blood"
        (self.root / "source/src/game.blood").write_bytes(example.read_bytes())
        disk = self.call("source.inspect", PROJECT)
        project = self.call("source.reconcile", dict(PROJECT, expected_revision=disk["project_revision"],
                            disk_digest=disk["disk_digest"], idempotency_key="adopt-game"))
        cue = self.footsteps()
        surfaces = ["stone", "stone", "wood", "wood", "grass"]
        events = [dict(id=i + 1, tick=i, name=cue, surface=name, emitter=1, seed=41)
                  for i, name in enumerate(surfaces)]
        audition, report = self.listen(cue, 6, "audition", events=events)
        self.bind(cue, 6, cue)
        self.activate(cue)
        link = self.call("audio.link", dict(PROJECT, event=cue, expected_binding_revision=1,
                         expected_content_revision=self.call("content.pin", PROJECT)["revision"],
                         idempotency_key="link"))
        staged = self.call("project.stage", dict(PROJECT, expected_revision=0,
                           expected_content_revision=link["content_revision"], license="Apache-2.0",
                           notice="Ichor footsteps example", idempotency_key="stage"))
        ticket = self.call("content.prepare", dict(PROJECT, expected_revision=staged["content_revision"]))
        content = self.call("content.publish", dict(PROJECT, attempt=ticket["attempt"]))
        generation = content["content_generation"]
        source = dict(PROJECT, expected_revision=project["project_revision"], content_generation=generation)
        build = self.call("code.build", dict(source, profile="release", source_digest=project["source_digest"],
                                            idempotency_key="build"))
        self.call("code.restart", dict(source, build_digest=build["build_digest"], idempotency_key="start"))
        scene = self.call("session.snapshot", dict(PROJECT, target="project", scene_id="scene-main"))
        world = self.call("session.snapshot", dict(target="world", world_id="play"))
        run = self.call("run.start_authored", dict(PROJECT, target="run", scene_id="scene-main", object_id="root",
                        build_digest=build["build_digest"], expected_revision=scene["revision"],
                        session_incarnation=world["observation"]["session_incarnation"],
                        content_generation=generation, idempotency_key="open"))

        def at(snapshot):
            return dict(target="run", world_id=snapshot["world_id"], expected_revision=snapshot["revision"],
                        expected_observation=snapshot["observation"], content_generation=snapshot["content_generation"])

        played = self.call("run.play", dict(at(run), idempotency_key="walk", actions=[1] * 5))
        self.call("run.audio", at(played), writer="a", error="capability.denied")
        self.call("run.audio", at(run), error="conflict.stale_revision")
        mix = self.call("run.audio", at(played))
        self.assertEqual(mix, self.call("run.audio", at(played)))
        self.assertEqual([s["event"]["surface"] for s in mix["intents"]], surfaces)
        self.assertEqual([s["selected"] for s in mix["intents"]], [s["selected"] for s in report["intents"]])
        self.assertTrue(mix["intents"][-1]["fallback"])
        data = base64.b64decode(mix["wav_base64"], validate=True)
        self.assertEqual(hashlib.sha256(data).hexdigest(), mix["sha256"])
        with wave.open(io.BytesIO(data), "rb") as audio:
            self.assertEqual(audio.readframes(audio.getnframes()), struct.pack(f"<{len(audition)}h", *audition))

        job = self.call("export.prepare", dict(PROJECT, revision=scene["revision"], roots=staged["roots"],
                        build_digest=build["build_digest"], current_only=True, idempotency_key="export",
                        content_generation=generation, project_snapshot=content["project_snapshot"]))
        package = self.call("export.publish", dict(job_id=job["job_id"]))["package_hash"]

        # Publish a different fallback while the first run still owns its audio and camera.
        view = dict(width=96, height=60)
        frame = self.call("run.visual", dict(at(played), view=view))
        self.call("audio.edit", pin(cue, 6, 6, "change-fallback", fallback="wood-b"))
        self.cook(cue, 7, 6)
        self.bind(cue, 7, cue, 1)
        self.activate(cue, 1)
        replacement = self.call("audio.link", dict(PROJECT, event=cue, expected_binding_revision=2,
                                expected_content_revision=self.call("content.pin", PROJECT)["revision"],
                                idempotency_key="relink"))
        next_ticket = self.call("content.prepare", dict(PROJECT, expected_revision=replacement["content_revision"]))
        current = self.call("content.publish", dict(PROJECT, attempt=next_ticket["attempt"]))["content_generation"]
        self.assertNotEqual(current, generation)
        next_source = dict(source, content_generation=current)
        next_build = self.call("code.build", dict(next_source, profile="release", source_digest=project["source_digest"],
                                                  idempotency_key="rebuild"))["build_digest"]
        self.call("code.restart", dict(next_source, build_digest=next_build, idempotency_key="restart"))
        later = self.call("run.start_authored", dict(PROJECT, target="run", scene_id="scene-main", object_id="root",
                          build_digest=next_build, expected_revision=scene["revision"], content_generation=current,
                          session_incarnation=run["observation"]["session_incarnation"], idempotency_key="open-later"))
        walked = self.call("run.play", dict(at(later), idempotency_key="walk-later", actions=[1] * 5))
        changed = self.call("run.audio", at(walked))
        self.assertNotEqual(changed["sha256"], mix["sha256"])
        self.assertEqual(changed["intents"][-1]["selected"], "wood-b")
        picture = self.call("run.visual", dict(at(walked), view=view))
        self.assertEqual(picture["evidence"]["pin"]["context"]["content_generation"], current)
        self.assertEqual(self.call("run.visual", dict(at(played), view=view)), frame)
        self.assertEqual(self.call("run.audio", at(played)), mix)
        self.call("run.audio", dict(at(played), content_generation=current), error="conflict.content_generation")
        self.call("run.close", dict(at(walked), idempotency_key="release"))
        self.call("run.visual", dict(at(walked), view=view), error="run.closed")
        self.call("run.audio", at(walked), error="run.closed")
        self.call("asset.revoke", dict(PROJECT, expected_revision=self.call("content.pin", PROJECT)["revision"],
                                      asset_id=cue, idempotency_key="revoke"))
        self.call("run.audio", at(played), error="asset.rights")
        self.assertIs(self.call("server.stop", {}), True)
        self.assertEqual(self.server.wait(timeout=10), 0)
        (self.root / "source").rename(self.root / "offline")
        installed = self.root / "installed"
        subprocess.run([BUILD / "ichor-install", "install", installed, self.root / "packages" / package,
                        package], check=True, capture_output=True, timeout=30)
        observed = []
        for batch in ("[1]", "[1,1]", "[1,1]"):
            result = json.loads(subprocess.check_output([BUILD / "ichor-install", "play", installed, package,
                                                        "--actions", batch], timeout=30))
            observed.extend(result["intents"])
            self.assertNotIn("history", result)
            self.assertNotIn("wav_base64", result)
        self.assertEqual(observed, mix["intents"])
        status = json.loads(subprocess.check_output([BUILD / "ichor-install", "status", installed], timeout=30))
        self.assertNotIn("history", status["save"]["runs"][0])


if __name__ == "__main__":
    unittest.main()
