"""One local co-op smoke test against the ordinary CLI and authenticated service."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ipc"))
import check as ipc


class LocalCoop(unittest.TestCase):
    def test_shared_play(self):
        app = ipc.LocalIPC()
        app.setUp()
        self.addCleanup(app.doCleanups)
        app.start("local")
        call = app.cli
        info = call("owner", "session.info", {})
        pins = dict(project_id=info["project_id"], expected_revision=info["revision"],
                    content_generation=info["content_generation"],
                    session_incarnation=info["session_incarnation"], player="a",
                    genre="shooter", seed=101, idempotency_key="round-1")
        call("owner", "net.open", dict(pins, player="agent"), error="net.unknown_identity", status=1)
        invitation = call("owner", "net.open", pins)
        room = {"network_id": invitation["network_id"]}
        offer = invitation["manifest"]
        call("viewer", "net.snapshot", room, error="capability.denied", status=4)
        call("agent", "net.join", dict(room, manifest=offer), error="capability.denied", status=4)
        call("b", "net.snapshot", room, error="net.missing", status=1)
        call("a", "net.join", dict(room, manifest=dict(offer, schema=99)), error="net.incompatible", status=1)
        self.assertEqual(call("a", "net.snapshot", room), invitation)
        joined = call("a", "net.join", dict(room, manifest=offer))
        self.assertEqual(joined["phase"], "active")
        call("a", "net.step", room, error="capability.denied", status=4)
        move = {"x": 1, "y": 0}
        prediction = dict(room, first_tick=1, frames=[move, move])
        call("a", "net.predict", dict(prediction, frames=[move, dict(move, x=2)]),
             error="net.invalid", status=1)
        self.assertEqual(call("owner", "net.snapshot", room), joined)
        ahead = call("a", "net.predict", prediction)
        self.assertEqual((ahead["predicted_tick"], ahead["confirmed_tick"]), (2, 0))
        fire = dict(room, first_tick=1, frames=[dict(attack=True, interact=False, brake=True)])
        fixed = call("owner", "net.step", fire)
        self.assertEqual(fixed["last_report"]["corrected_from"], 1)
        self.assertEqual(fixed["last_report"]["replayed"], 1)
        self.assertEqual(len(fixed["last_report"]["intents"]), 1)
        self.assertLess(fixed["predicted_position"]["x"], ahead["predicted_position"]["x"])
        call("owner", "net.step", fire, error="conflict.stale_tick", status=3)
        last = call("owner", "net.step", dict(room, first_tick=2, frames=[dict(attack=False, interact=False)]))
        self.assertEqual(call("a", "net.snapshot", room), last)
        self.assertEqual(last["predicted_position"], last["confirmed_position"])
        replay = call("a", "net.replay", room)
        self.assertEqual((replay["tick"], replay["intent_count"]), (2, 1))
        self.assertEqual(replay["checkpoint_hash"], last["checkpoint_hash"])
        self.assertIs(call("owner", "net.close", room), True)
        call("a", "net.replay", room, error="net.missing", status=1)
        call("owner", "net.open", pins, error="idempotency.reused", status=3)
        self.assertNotIn(room["network_id"].encode(), app.project.read_bytes())
        app.stop()


if __name__ == "__main__":
    unittest.main()
