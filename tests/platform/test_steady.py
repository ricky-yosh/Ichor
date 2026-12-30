"""Recheck and perturb in-memory copies of the Linux interruption traces."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/platform"))
import steady

EVIDENCE = ROOT / "build/steady-evidence"


class Steady(unittest.TestCase):
    def traces(self):
        for fixture in steady.PLAN["fixtures"]:
            records = self.load(fixture["id"])
            yield fixture, records, [r for r in records if r["stage"] == "unloaded"]

    def load(self, key):
        return [json.loads(line) for line in (EVIDENCE / f"{key}.jsonl").read_text().splitlines()]

    def test_registered_software_run(self):
        registration = json.loads((EVIDENCE / "registration.json").read_bytes())
        self.assertEqual(registration["profile"], steady.PROFILE)
        summary = json.loads((EVIDENCE / "summary.json").read_bytes())
        self.assertEqual(summary["outcome"], "pass")
        self.assertEqual(summary["qualification"], "incomplete")
        for fixture in steady.PLAN["fixtures"]:
            key = fixture["id"]
            self.assertEqual(steady.evaluate(self.load(key), fixture), summary["results"][key])

    def test_rss_limit_checks_every_unload(self):
        first = steady.PROFILE["warmup"]
        for fixture, records, unloads in self.traces():
            limit = unloads[first - 1]["rss_bytes"] + steady.PROFILE["runtime_rss_allowance_bytes"]
            for row in unloads[first:]:
                with self.subTest(game=fixture["id"], cycle=row["index"]):
                    original = row["rss_bytes"]
                    row["rss_bytes"] = limit
                    steady.evaluate(records, fixture)
                    row["rss_bytes"] += 1
                    with self.assertRaisesRegex(steady.Regression, "exceeds"):
                        steady.evaluate(records, fixture)
                    row["rss_bytes"] = original

    def test_missing_rss_cannot_use_peak(self):
        for fixture, records, unloads in self.traces():
            with self.subTest(game=fixture["id"]):
                unloads[-1]["peak_rss_bytes"] = unloads[-1]["rss_bytes"]
                unloads[-1]["rss_bytes"] = None
                with self.assertRaisesRegex(ValueError, "live RSS"):
                    steady.evaluate(records, fixture)

    def test_missing_continuation(self):
        for fixture, records, _ in self.traces():
            with self.subTest(game=fixture["id"]):
                with self.assertRaisesRegex(ValueError, "sequence"):
                    steady.evaluate(records[:-1], fixture)
                records[2]["resume"] = None
                with self.assertRaisesRegex(ValueError, "continuation"):
                    steady.evaluate(records, fixture)

    def test_leaked_and_missing_resources(self):
        for fixture, records, unloads in self.traces():
            row = unloads[-1]["sample"]
            for stage in ("loaded", "unloaded"):
                for kind in ("bodies", "voices", "fences"):
                    with self.subTest(game=fixture["id"], stage=stage, resource=kind):
                        previous = row[stage][kind]
                        row[stage][kind] = 0 if previous else 1
                        with self.assertRaisesRegex(steady.Regression, "resource"):
                            steady.evaluate(records, fixture)
                        row[stage][kind] = previous

    def test_substituted_fixture_is_rejected(self):
        cases = list(self.traces())
        self.assertGreaterEqual(len(cases), 2)
        for i, (fixture, _, _) in enumerate(cases):
            with self.subTest(game=fixture["id"]):
                with self.assertRaisesRegex(ValueError, "fixture drift"):
                    steady.evaluate(cases[i - 1][1], fixture)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        EVIDENCE = Path(sys.argv.pop(1))
    unittest.main()
