"""Exercise durable private recordings across real run and server lifetimes."""

import unittest

import templates


class Recordings(unittest.TestCase):
    def test_private_recording(self):
        game = templates.Journeys()
        self.addCleanup(game.doCleanups)
        game.launch("roguelike")
        game.play(1, 1, 1)
        current = game.run_state
        project = templates.live.gamecode.PROJECT
        call = game.app.cli
        self.assertEqual(call("run.recordings", project), [])
        active = call("run.recording", templates.live.at_snapshot(current))
        save = templates.live.command(current, "save", name="Key pickup")
        summary = call("run.record", save)
        self.assertEqual(summary["sha256"], active["sha256"])
        self.assertEqual(summary["ticks"], 3)
        self.assertEqual(call("run.record", save), summary)
        call("run.record", dict(save, name="Other"), error="idempotency.reused")
        call("run.play", templates.live.command(current, "save", actions=[0]), error="idempotency.reused")
        game.close()

        game.app.start("reopened")
        self.assertEqual(call("run.recordings", project), [summary])
        self.assertEqual(call("run.record", save), summary)
        read = dict(project, recording_id=summary["recording_id"])
        call("run.read_recording", read, writer="a", error="capability.denied")
        call("run.read_recording", dict(read, project_id="other"), error="scope.invalid")
        self.assertEqual(call("run.read_recording", read), active)
        call("run.replay_recording", dict(read, event_tick=4), error="validation.failed")
        verified = call("run.replay_recording", dict(read, event_tick=3))
        self.assertEqual(verified["moment"]["events"], current["authored"]["game"]["events"])
        self.assertEqual(verified["sha256"], active["sha256"])
        self.assertEqual(verified["verified_ticks"], 3)
        self.assertEqual(verified["final_digest"], active["ticks"][-1]["digest"])

        discard = dict(read, idempotency_key="discard")
        call("run.discard_recording", discard, writer="a", error="capability.denied")
        result = call("run.discard_recording", discard)
        self.assertEqual(result, dict(recording_id=read["recording_id"], discarded=True))
        game.app.stop()

        game.app.start("discarded")
        self.assertEqual(call("run.discard_recording", discard), result)
        self.assertEqual(call("run.recordings", project), [])
        call("run.read_recording", read, error="recording.missing")
        call("run.record", save, error="recording.missing")
        game.app.stop()


if __name__ == "__main__":
    unittest.main()
