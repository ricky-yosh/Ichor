"""Exercise the Linux release checker against private copies of a real run."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/platform"))
import check
import repro

EVIDENCE = ROOT / "build/repro-evidence"


class Release(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = shutil.copytree(EVIDENCE, Path(tmp.name) / "copy")
        self.root = self.out / "release"
        self.trace = self.root / "delivery.jsonl"
        self.log = [json.loads(line) for line in self.trace.read_text().splitlines()]

    def verify(self):
        self.trace.write_text("".join(json.dumps(row) + "\n" for row in self.log))
        repro.evaluate(self.out)

    def test_exact_recheck_never_qualifies(self):
        result = repro.evaluate(self.out)
        self.assertEqual(result, json.loads((self.out / "summary.json").read_text()))
        self.assertEqual(result["outcome"], "pass")
        self.assertEqual(result["qualification"], "incomplete")
        self.assertFalse(result["publication_allowed"])
        self.assertEqual(result["packages"]["a"], result["packages"]["repeat"])
        self.assertEqual(len(set(result["packages"].values())), 3)
        with self.assertRaisesRegex(AssertionError, "wrong package"):
            check.package_snapshot(self.root / "a")  # Mac profile still refuses a Linux release.

    def test_changed_payload_and_undeclared_file(self):
        folder = self.root / "repeat"
        (folder / "NOTICE.txt").write_text("changed")
        with self.assertRaisesRegex(AssertionError, "payload hashes"):
            repro.evaluate(self.out)
        (folder / "leftover").touch()
        with self.assertRaisesRegex(AssertionError, "declared regular files"):
            repro.evaluate(self.out)

    def test_mode_difference_even_with_identical_hashes(self):
        (self.root / "repeat/game").chmod(0o720)
        with self.assertRaisesRegex(AssertionError, "differs before publication"):
            repro.evaluate(self.out)

    def test_equal_manifest_values_do_not_hide_changed_bytes(self):
        path = self.root / "repeat/manifest.json"
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(AssertionError, "differs before publication"):
            repro.evaluate(self.out)

    def test_reused_retained_file_is_incomplete(self):
        path = self.root / "repeat/game"
        path.unlink()
        path.hardlink_to(self.root / "a/game")
        with self.assertRaisesRegex(ValueError, "aliases the repeat"):
            repro.evaluate(self.out)

    def test_lineage_and_import_recipe_drift_are_incomplete(self):
        path = self.root / "repeat/manifest.json"
        manifest = json.loads(path.read_text())
        path.write_text(json.dumps(dict(manifest, project_lineage="f" * 64)))
        with self.assertRaisesRegex(ValueError, "lineage drift"):
            repro.evaluate(self.out)
        manifest["products"][0]["recipe"]["environment"]["importer_version"] += 1
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "different export inputs"):
            repro.evaluate(self.out)

    def test_reused_or_changed_build_request(self):
        repeat = repro.staged_builds(self.log)[1]["params"]
        repeat["source_digest"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "compiler inputs"):
            self.verify()
        repeat["idempotency_key"] = "build-a"
        with self.assertRaisesRegex(ValueError, "three fresh compiler"):
            self.verify()

    def test_missing_or_duplicated_stage(self):
        stages = [row for row in self.log if row["event"] == "stage"]
        stages[1]["job_id"] = stages[0]["job_id"]
        with self.assertRaisesRegex(ValueError, "stage receipts"):
            self.verify()
        self.log.remove(stages[1])
        with self.assertRaisesRegex(ValueError, "stage receipts"):
            self.verify()

    def test_reduced_release_cannot_retain_paint(self):
        reduced = self.root / "reduced"
        bundle = json.loads((reduced / "content.json").read_text())
        original = json.loads((self.root / "a/content.json").read_text())
        paint = next(p for p in original["products"] if p["asset_id"] == "paint")
        bundle["products"].append(paint)
        (reduced / "content.json").write_text(json.dumps(bundle))
        manifest = json.loads((reduced / "manifest.json").read_text())
        with self.assertRaisesRegex(AssertionError, "unexpected product closure"):
            repro.closure(reduced, "reduced", manifest)

    def test_observed_source_must_match_compiled_source(self):
        receipt = next(row for row in self.log if row["event"] == "stage")
        receipt["source"]["disk_digest"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "compiler or project"):
            self.verify()

    def test_receipt_after_publication_is_too_late(self):
        i = next(i for i, row in enumerate(self.log) if row["event"] == "stage" and row["key"] == "repeat")
        self.log[i], self.log[i + 1] = self.log[i + 1], self.log[i]
        with self.assertRaisesRegex(ValueError, "prepublication"):
            self.verify()

    def test_stage_receipt_must_match_prepublish_modes(self):
        receipt = next(row for row in self.log if row["event"] == "stage")
        receipt["files"]["game"]["mode"] ^= 0o020
        with self.assertRaisesRegex(AssertionError, "retained files"):
            self.verify()

    def test_changed_installed_step(self):
        tick = next(row for row in self.log if row["event"] == "tick")
        tick["after"]["x"] += 1
        with self.assertRaisesRegex(AssertionError, "fixed-tick"):
            self.verify()

    def test_missing_revision_cannot_pass(self):
        path = self.out / "registration.json"
        record = json.loads(path.read_text())
        record["revision"] = ""
        path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "missing or changed release registration"):
            self.verify()

    def test_unrelated_commit_cannot_certify_the_same_run(self):
        path = self.out / "registration.json"
        record = json.loads(path.read_text())
        # A well-formed tree SHA is not a commit, even if the blob list is identical.
        import subprocess
        record["revision"] = subprocess.check_output(
            ["git", "rev-parse", record["revision"] + "^{tree}"], text=True, cwd=ROOT).strip()
        path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "not a procedure commit"):
            self.verify()

    def test_other_archive_is_incomplete(self):
        path = self.out / "registration.json"
        record = json.loads(path.read_text())
        record["archive"] = "0" * 64
        path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "missing or changed release registration"):
            self.verify()

    def test_cached_result_cannot_pass(self):
        path = self.out / "native.json"
        report = json.loads(path.read_text())
        report["cached"] = 1
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "fresh native"):
            repro.evaluate(self.out)


if __name__ == "__main__":
    EVIDENCE = Path(sys.argv[1])
    unittest.main(argv=[sys.argv[0]])
