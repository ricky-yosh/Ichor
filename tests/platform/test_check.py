"""Negative controls over a copy of a real local run. Never edit the original."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/platform"))
import check

EVIDENCE = ROOT / "build/platform-evidence"


class Checker(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = shutil.copytree(EVIDENCE, Path(tmp.name) / "copy")

    def edit(self, name, change):
        path = self.out / name
        rows = json.loads(path.read_bytes())
        change(rows)
        check.save(path, rows)

    def test_registered_local_observations_never_qualify(self):
        report = check.make_report(self.out)
        self.assertEqual(report, json.loads((self.out / "summary.json").read_bytes()))
        self.assertEqual(report["errors"], {})
        self.assertEqual(report["qualification"], "incomplete")
        self.assertFalse(report["publication_allowed"])
        self.assertEqual(set(report["outcomes"]), set(check.owners()))
        for key in ("QUAL-02", "QUAL-03", "QUAL-04", "QUAL-09", "PERF-02", "PERF-03", "PERF-04"):
            self.assertEqual(report["outcomes"][key], "incomplete")
        for key in ("QUAL-01", "QUAL-05", "QUAL-06", "QUAL-07", "QUAL-08", "PERF-05", "PERF-06"):
            self.assertEqual(report["outcomes"][key], "pass")
        self.assertEqual(report["metrics"]["game-2d-room-v1"]["native"]["playback_ns"]["count"], 5)

    def test_missing_sample_is_incomplete(self):
        self.edit("game-3d-arena-v1-native.json", lambda rows: rows.pop())
        report = check.make_report(self.out)
        self.assertEqual(report["outcomes"]["PERF-01"], "incomplete")
        self.assertIn("raw samples", report["errors"]["performance"])

    def test_invalid_allocation_counts(self):
        for invalid in (-1, 0, False, 1.5):
            with self.subTest(count=invalid):
                self.edit("game-2d-room-v1-native.json", lambda rows: rows[2].update(playback_allocations=invalid))
                report = check.make_report(self.out)
                self.assertIn("allocation", report["errors"]["performance"])
                self.assertEqual(report["outcomes"]["PERF-01"], "incomplete")

    def test_unavailable_timing_keeps_independent_observations(self):
        self.edit("game-3d-arena-v1-native.json", lambda rows: rows[2].update(extract_ns=0))
        self.edit("registration.json", lambda item: item["env"]["timing_lanes"]["submit_ns"].update(queue="gpu"))
        report = check.make_report(self.out)
        for lane in ("submit_ns", "extract_ns"):
            self.assertFalse(report["metrics"]["timing_lanes"][lane]["available"])
        self.assertEqual(report["assertions"]["cpu-lanes"], "incomplete")
        self.assertEqual(report["outcomes"]["PERF-06"], "pass")

    def test_contradictory_refusal_and_cleanup_evidence(self):
        path = self.out / "packages/delivery.jsonl"
        lines = [json.loads(line) for line in path.read_text().splitlines()]
        for row in lines:
            if row["event"] == "unwind":
                row["exit"] = 0
            if row["event"] == "server-stop":
                row["removed"] = False
            if row["event"] == "no-publication":
                row["published"] = ["game"]
            if row.get("method") == "code.status":
                row["result"]["active"] = "unexpected"
            if row.get("method") == "code.build" and row.get("error") == "build.incompatible":
                row["method"] = "other"
        path.write_text("".join(json.dumps(row) + "\n" for row in lines))
        report = check.make_report(self.out)
        for key in ("unwind", "server-stop", "no-publication", "missing-toolchain", "unsupported-module"):
            self.assertEqual(report["assertions"][key], "fail")

    def test_staged_builds_and_vertical_tick_are_independently_checked(self):
        path = self.out / "packages/delivery.jsonl"
        records = [json.loads(line) for line in path.read_text().splitlines()]
        tick = next(row for row in records if row["event"] == "tick" and row["before"]["action"] == 3)
        tick["after"]["y"] = 0
        path.write_text("".join(json.dumps(row) + "\n" for row in records))
        self.assertEqual(check.make_report(self.out)["assertions"]["headless-installed-ticks"], "fail")
        tick["after"]["y"] = 1
        repeat = next(row for row in records if row.get("method") == "code.build"
                      and row["params"]["idempotency_key"] == "build-repeat")
        repeat["params"]["idempotency_key"] = "build-a"
        path.write_text("".join(json.dumps(row) + "\n" for row in records))
        self.assertIn("three fresh compiler invocations", check.make_report(self.out)["errors"]["delivery"])

    def test_missing_build_revision(self):
        self.edit("game-2d-room-v1-native.json", lambda rows: rows[2]["manifest"].update(build_revision=""))
        self.assertEqual(check.make_report(self.out)["outcomes"]["PERF-01"], "incomplete")

    def test_obsolete_physics_adapter_is_incompatible(self):
        obsolete = f"ichor.reference/1/blood-{check.PLAN['compiler']}"
        self.edit("game-3d-arena-v1-native.json",
                  lambda rows: rows[2]["manifest"].update(backend_revision=obsolete))
        self.assertIn("drift", check.make_report(self.out)["errors"]["performance"])

    def test_changed_seed_is_incompatible(self):
        self.edit("game-2d-room-v1-native.json", lambda rows: rows[2]["manifest"].update(seed=42))
        self.assertIn("drift", check.make_report(self.out)["errors"]["performance"])

    def test_missing_memory_counter_and_false_fallback(self):
        self.edit("game-2d-room-v1-fallback.json",
                  lambda rows: rows[1].update(rss_after_bytes=None, fallback=""))
        report = check.make_report(self.out)
        self.assertEqual(report["assertions"]["resident-samples"], "incomplete")
        self.assertEqual(report["outcomes"]["PERF-06"], "fail")
        self.assertEqual(report["qualification"], "failed")

    def test_capture_divergence_and_stale_handle_fail(self):
        self.edit("game-3d-arena-v1-trace.json", lambda rows: rows[1].update(checkpoint="sha256:" + 64 * "0"))
        self.edit("lifecycle.json", lambda item: item.update(invalidated=False))
        report = check.make_report(self.out)
        self.assertEqual(report["outcomes"]["PERF-05"], "fail")
        self.assertEqual(report["outcomes"]["QUAL-05"], "fail")

    def test_exact_package_input_drift_and_output_difference(self):
        folders = self.out / "packages"
        first = check.package_snapshot(folders / "a")
        repeat = check.package_snapshot(folders / "repeat")
        self.assertEqual(check.package_comparison(first, repeat), "pass")
        repeat[0]["revision"] += 1
        self.assertEqual(check.package_comparison(first, repeat), "incomplete")
        game = folders / "repeat/game"
        game.chmod(game.stat().st_mode ^ 0o020)
        report = check.make_report(self.out)
        self.assertEqual(report["outcomes"]["QUAL-08"], "fail")

    def test_undeclared_file_and_hash_mismatch(self):
        root = self.out / "packages/b"
        (root / "NOTICE.txt").write_text("edited")
        self.assertEqual(check.make_report(self.out)["qualification"], "failed")
        (root / "undeclared").touch()
        with self.assertRaisesRegex(AssertionError, "declared regular files"):
            check.package_snapshot(root)

    def test_stale_registration(self):
        self.edit("registration.json", lambda item: item["profile"].update(package_ignore=["game"]))
        with self.assertRaisesRegex(ValueError, "registration"):
            check.make_report(self.out)


if __name__ == "__main__":
    EVIDENCE = Path(sys.argv[1])
    unittest.main(argv=[sys.argv[0]])
