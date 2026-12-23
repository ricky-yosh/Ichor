"""AG-DIAG-001/002 with the development server and both supported CLIs."""

import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ipc"))
import check as ipc


class DevelopmentDiagnostics(unittest.TestCase):
    def test_opt_in_and_protected_retrieval(self):
        server = ipc.LocalIPC()
        server.setUp()
        self.addCleanup(server.doCleanups)
        server.start("dev", development=True)

        def debug(method, params=None, **kwargs):
            return server.cli("debug", method, params or {}, debug=True, **kwargs)

        methods = ["debug.dump", "debug.trace", "debug.capture", "debug.profile",
                   "debug.diagnostics.status", "debug.diagnostics.stop", "debug.diagnostics.get"]
        entries = debug("control.discover", {"ids": methods})["entries"]
        self.assertEqual(sorted(item["id"] for item in entries), sorted(methods))
        self.assertFalse(server.cli("owner", "control.discover", {"ids": methods})["entries"])
        # A host with world.open starts the authored play world. Older fixture
        # hosts open the paused-door example at launch.
        can_open = server.cli("owner", "control.discover", {"ids": ["world.open"]})["entries"]
        scope = {"target": "world", "world_id": "play" if can_open else "w4"}
        initial = server.cli("owner", "session.snapshot", scope)

        def command(view, key, **extra):
            return dict(scope, expected_revision=view["revision"], expected_observation=view["observation"],
                        content_generation=view["content_generation"], idempotency_key=key, **extra)

        paused = debug("debug.pause", command(initial, "private-marker-pause"))
        self.assertEqual(debug("debug.diagnostics.status"), {"active": False, "retained": False})
        opts = dict(scope, session_incarnation=paused["observation"]["session_incarnation"],
                    duration_ms=60000, through_tick=paused["tick"] + 1, sample_every=1,
                    categories=["input"], max_bytes=8192)
        debug("debug.trace", dict(opts, max_bytes=1), error="diagnostic.incomplete", status=5)
        debug("debug.profile", dict(opts, categories=["gpu"]), error="diagnostic.unavailable", status=5)
        self.assertFalse(debug("debug.diagnostics.status")["retained"])
        summary = debug("debug.trace", opts)
        self.assertEqual(summary["status"], "running")
        self.assertEqual(debug("debug.diagnostics.status")["reference"], summary["reference"])
        self.assertNotIn("artifact", summary)
        manifest = summary["manifest"]
        self.assertEqual(manifest["operation"], "debug.trace")
        self.assertEqual(manifest["settings"], opts)
        self.assertEqual(manifest["content_generation"], initial["content_generation"])
        self.assertEqual(manifest["observation"], paused["observation"])
        self.assertTrue(manifest["instrumented"] and manifest["build"] and manifest["perturbation"])
        self.assertFalse(manifest["upload"] or manifest["baseline"])
        pending = debug("debug.queue", command(paused, "private-marker-queue",
                                               tick=paused["tick"] + 1, action="private-marker-action"))
        after = debug("debug.step", command(pending, "private-marker-step"))
        ref = {"reference": summary["reference"]}
        self.assertEqual(debug("debug.diagnostics.stop", ref)["status"], "succeeded")
        get = summary["retrieve"]
        server.cli("owner", get, ref, debug=True, error="capability.denied", status=4)
        server.cli("debug", get, ref, error="capability.denied", status=4)
        result = debug(get, ref)
        self.assertNotIn("private-marker", json.dumps(result))
        raw = result["artifact"]
        self.assertEqual(result["bytes"], len(json.dumps(raw, separators=(",", ":")).encode()))
        self.assertLessEqual(result["bytes"], opts["max_bytes"])
        self.assertEqual([item["operation"] for item in raw["samples"]], ["debug.queue"])
        self.assertEqual(raw["samples"][0]["live_trace_id"], pending["trace_id"])
        self.assertNotIn(summary["reference"], json.dumps(debug("debug.fault.inspect")))
        profile = debug("debug.profile", dict(opts, categories=["clock"]))
        debug("debug.resume", command(after, "resume"))
        timing = debug(get, {"reference": profile["reference"]})
        self.assertGreater(timing["artifact"]["samples"][0]["elapsed_ns"], 0)
        debug(get, ref, error="diagnostic.missing", status=1)
        debug("debug.diagnostics.stop", {"reference": profile["reference"]})
        geometry = debug("debug.capture", dict(opts, categories=["geometry"]))
        capture = debug(get, {"reference": geometry["reference"]})["artifact"]
        self.assertFalse(capture["manifest"]["baseline"])
        self.assertEqual(capture["samples"][0]["geometry"], [obj["position"] for obj in after["objects"]])
        self.assertNotIn("private-marker", json.dumps(capture))
        server.stop()
        self.assertNotIn(summary["reference"].encode(), server.project.read_bytes())


if __name__ == "__main__":
    unittest.main()
