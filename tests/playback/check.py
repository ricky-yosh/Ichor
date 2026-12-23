"""Smoke the release CLI and a cold server using a published level ending."""

import base64
import hashlib
import io
import struct
import sys
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audio"))
import check as audio


class LinkedMusic(unittest.TestCase):
    def test_cold_ending(self):
        app = audio.Audio()
        self.addCleanup(app.doCleanups)
        app.setUp()
        cue, event = "credits", "level.one.complete"
        song = dict(id=cue, revision=1, rights=audio.RIGHTS, notes=[
            dict(id="first", start=0, length=48, pitch=69),
            dict(id="last", start=48, length=48, pitch=76),
        ])
        app.call("audio.save", dict(source=song, expected_revision=0, expected_generation=0,
                                     idempotency_key="save"))
        product = app.cook(cue, 1)
        dry, _ = app.listen(cue, 1, "reference")
        app.bind(cue, 1, event)
        linked = app.call("audio.link", dict(audio.PROJECT, event=event, expected_binding_revision=1,
                          expected_content_revision=0, idempotency_key="attach"))
        ticket = app.call("content.prepare", dict(audio.PROJECT, expected_revision=linked["content_revision"]))
        pin = app.call("content.publish", dict(audio.PROJECT, attempt=ticket["attempt"]))
        app.restart()
        project = dict(audio.PROJECT, expected_revision=0, content_generation=pin["content_generation"])
        run = app.call("game.run", dict(project, audio=True, genre="roguelike", ticks=90, seed=101, inputs=[
            dict(tick=1, action="right", pressed=True),
            dict(tick=60, action="right", pressed=False),
            dict(tick=60, action="interact", pressed=True),
        ]))
        recording = run["recording"]
        ending = [i for i in recording["intents"] if i["event"]["name"] == event]
        self.assertEqual([(i["product_hash"], i["start"]) for i in ending], [(product, 60 * 800)])
        data = base64.b64decode(run["wav_base64"], validate=True)
        self.assertEqual(recording["audio_hash"], "sha256:" + hashlib.sha256(data).hexdigest())
        with wave.open(io.BytesIO(data), "rb") as mix:
            self.assertEqual(mix.getparams()[:3], (1, 2, 48000))
            mix.setpos(ending[0]["start"])
            self.assertEqual(mix.readframes(len(dry)), struct.pack(f"<{len(dry)}h", *dry))
        replay = app.call("game.replay", dict(project, recording=recording, audio=True))
        self.assertEqual(replay["wav_base64"], run["wav_base64"])


if __name__ == "__main__":
    unittest.main()
