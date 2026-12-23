"""Point at one of two simultaneous events from a verified private Scene@2 run."""

from pathlib import Path
import runpy
import unittest


templates = runpy.run_path(str(Path(__file__).resolve().parents[1] / "playback" / "templates.py"))
live = templates["live"]


def selection(trace, events, name):
    index = next(i for i, event in enumerate(events) if event["name"] == name)
    source = events[index].get("source") or "@world"
    run = f"authored-v2:{trace['sha256']}"
    occurrence = dict(run_id=run, tick=3, phase="tick", domain="authored", emitter=source, ordinal=index + 1)
    reference = dict(object_id=source, placement_id=run, attachment="event", reach="take", occurrence=occurrence)
    return dict(project_id=trace["project_id"], scene_id=trace["scene_id"],
                expected_revision=trace["project_revision"], content_generation=trace["content_generation"],
                reference=reference)


class AuthoredPoint(unittest.TestCase):
    def test_private_replay_correction(self):
        game = templates["Journeys"]()
        self.addCleanup(game.doCleanups)
        game.launch("roguelike")
        game.play(1, 1, 1)
        current = game.run_state
        call = game.app.cli
        trace = call("run.recording", live.at_snapshot(current))
        events = current["authored"]["game"]["events"]
        move = selection(trace, events, "move")
        pickup = selection(trace, events, "pickup")
        call("point.resolve", move, error="reference.missing")
        verified = call("run.replay", live.command(current, "verify", sha256=trace["sha256"], event_tick=3))
        self.assertEqual(verified["moment"]["events"], events)
        self.assertEqual(call("point.resolve", move), move)
        call("point.resolve", move, writer="a", error="reference.missing")
        grant = dict(move, instruction="Check the pickup cue", writer="agent", idempotency_key="grant")
        issued = call("point.grant", grant)
        lookup = dict(task_id=issued["task_id"])
        self.assertEqual(call("point.inspect", lookup, writer="agent"), issued)
        correction = dict(pickup, **lookup, binding_version=1, idempotency_key="fix")
        corrected = call("point.correct", correction)
        self.assertEqual(corrected["binding_version"], 2)
        self.assertEqual(corrected["reference"], pickup["reference"])
        self.assertEqual(corrected["instruction"], grant["instruction"])
        self.assertEqual(call("point.inspect", lookup, writer="agent"), corrected)

        saved = call("run.record", live.command(current, "save", name="Key pickup"))
        call("run.close", live.command(current, "close"))
        call("point.inspect", lookup, writer="agent", error="reference.missing")
        call("point.grant", grant, error="reference.missing")
        read = dict(live.gamecode.PROJECT, recording_id=saved["recording_id"])
        call("run.replay_recording", dict(read, event_tick=3))
        self.assertEqual(call("point.inspect", lookup, writer="agent"), corrected)
        call("run.discard_recording", dict(read, idempotency_key="discard"))
        call("point.inspect", lookup, writer="agent", error="reference.missing")
        self.assertTrue(call("point.revoke", dict(lookup, binding_version=2, idempotency_key="revoke"))["revoked"])
        game.app.stop()


if __name__ == "__main__":
    unittest.main()
