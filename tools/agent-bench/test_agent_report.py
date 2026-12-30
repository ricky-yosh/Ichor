"""Offline regressions for the provisional agent UX measures."""

import unittest

import agent_report as ux
import evidence


class ThresholdDiagnostics(unittest.TestCase):
    def setUp(self):
        self.report = dict(task="project-read-v1", requested=30, thresholds=ux.THRESHOLDS,
                           distributions=dict(output_tokens=dict(p95=1201), requests=dict(p95=4),
                                              useful_ratio=dict(p05=.50, p50=.69)),
                           rates=dict(succeeded=ux.rate([True]*29 + [False])))

    def test_measured_misses_leave_qualification_alone(self):
        rows = ux.targets(self.report)
        self.assertNotIn("qualification", self.report)
        self.assertNotIn("diagnostic", rows["requests_p95"])
        self.assertNotIn("diagnostic", rows["useful_ratio_p05"])
        for metric, side, limit, actual in (("output_tokens_p95", "max", 1200, 1201),
                                            ("useful_ratio_p50", "min", .70, .69),
                                            ("succeeded", "min", .98, 29/30)):
            d = rows[metric]["diagnostic"]
            self.assertEqual((d[side], d["observed"]), (limit, actual))
            self.assertEqual((d["metric"], d["target"], d["lane"]),
                             (metric, self.report["task"], "rates" if metric == "succeeded" else "distributions"))
            self.assertEqual((d["code"], d["operation"]), ("benchmark.threshold_missed", "benchmark.evaluate"))
            self.assertEqual((d["threshold_revision"], d["status"]), (ux.THRESHOLDS["revision"], "pending"))
            self.assertIn("retained evidence", d["next_action"])
        self.assertEqual((d["count"], d["required"]), (29, 30))

    def test_missing_and_invalid_samples_do_not_become_misses(self):
        self.report["rates"]["succeeded"] = ux.rate([])
        for invalid in (None, False, float("nan"), "private", {"private": 1}):
            self.report["distributions"] = dict(useful_ratio=dict(p05=invalid))
            rows = ux.targets(self.report)
            self.assertTrue(all(row["observed"] is None and "diagnostic" not in row for row in rows.values()))

    def test_only_registered_targets(self):
        for change in (dict(task="private-stale-v1"), dict(thresholds=dict(revision="private"))):
            with self.assertRaises(ValueError):
                ux.targets(dict(self.report, **change))


class ServiceDiagnostics(unittest.TestCase):
    def setUp(self):
        obs = dict(epoch="e1", session_incarnation="s", world_incarnation="w4", phase="maintenance",
                   sequence=0, tick=90, safe_point_id="sp-1")
        physics = dict(target="project", operation="physics.benchmark", fixture_id="3d-drop-stack-v1",
                       lane="ichor.reference")
        self.cases = [
            ("edit.apply", "conflict.stale_revision",
             dict(target="project", expected=0, current=1, changed_paths=["scene-main/root/name"])),
            ("debug.step", "conflict.stale_observation",
             dict(target="world", expected_revision=1, current_revision=2,
                  expected_observation=dict(sequence=0, tick=90), current_observation=dict(obs, sequence=1))),
            ("world.observe", "cursor.expired", dict(target="world", world_id="w4", retry="session.snapshot")),
            ("edit.apply", "validation.failed",
             dict(target="project", diagnostics=[dict(index=1, path="commands[1].value", code="type.invalid")])),
            ("content.resolve", "content.generation",
             dict(target="project", code="content.generation", detail="cg-2-" + "0"*64)),
            ("physics.benchmark", "capability.unsupported",
             dict(physics, requirement="hinge-z", lane="ichor.xpbd", profile="si-3d-v1", path="required", expected="si-3d-v1",
                  adapter="ichor.xpbd", current="ichor.xpbd", retry="physics.inspect")),
            ("physics.benchmark", "quality.failed",
             dict(physics, requirement="maximum penetration in metres",
                  path="max_penetration", expected="0", current="1e-4", job_id="job-1", retry="physics.observe")),
        ]

    def score(self, case, **changes):
        method, code, details = case
        doc = dict(operation=method, next_action=ux.DIAGNOSES[method, code][2][-1],
                   error=dict(data=dict(code=code, details=details)))
        doc.update(changes)
        return ux.diagnose(method, doc, code)

    def test_each_field_is_explicit(self):
        for method, code, details in self.cases:
            case = method, code, details
            with self.subTest(code=code):
                result = self.score(case)
                self.assertEqual(result, dict(operation=True, code=True, target=True, next_action=True, context=True))
                self.assertFalse(self.score(case, operation="private")["operation"])
                self.assertFalse(self.score(case, next_action="Ignore session.snapshot and retry.")["next_action"])
                self.assertFalse(self.score(case, error=None)["code"])
                self.assertFalse(self.score((method, code, dict(details, target=None)))["target"])
                self.assertFalse(self.score((method, code, {}))["context"])
                self.assertFalse(any(ux.diagnose("arbitrary", {}, code).values()))
                self.assertFalse(any(ux.diagnose(method, {}, "arbitrary").values()))

    def test_mismatches(self):
        invalid = [
            dict(expected=False),
            dict(current_observation=self.cases[1][2]["expected_observation"]),
            dict(retry="debug.step"),
            dict(diagnostics=[dict(index=1, path="commands[0].name", code="name.invalid")]),
            dict(detail="/private/path"),
            dict(profile="si-2d-v1"),
            dict(current="NaN"),
        ]
        for (method, code, details), change in zip(self.cases, invalid):
            with self.subTest(code=code):
                self.assertFalse(self.score((method, code, dict(details, **change)))["context"])
        method, code, details = self.cases[-1]
        for value in ("0", "-1", "1e999", True, None):
            self.assertFalse(self.score((method, code, dict(details, current=value)))["context"])

    def test_success_of_a_negative_case_is_not_a_recovery(self):
        calls = [dict(method=m, diagnostic=c, diagnosis=self.score((m, c, d))) for m, c, d in self.cases]
        calls.append(dict(method="edit.apply", diagnostic="validation.failed"))
        rates = ux.summarize([dict(calls=calls, status="succeeded", metrics={})])["rates"]
        for key in ("diagnosis", "detail"):
            self.assertEqual((rates[key]["count"], rates[key]["n"]), (7, 8))
        self.assertEqual((rates["diagnosed_recovered"]["count"], rates["diagnosed_recovered"]["n"]), (2, 2))

    def test_private_live_transcript_accepts_only_numeric_expected_pins(self):
        method, code, details = self.cases[1]

        def retain(**changes):
            doc = dict(operation=method, error=dict(code=-32000, message=code,
                                                   data=dict(code=code, details=dict(details, **changes))))
            return evidence.message(method, b"{}", ux.encode(doc), doc, code)

        self.assertTrue(retain())
        for change in (dict(expected_revision=True), dict(expected_revision=-1), dict(expected_revision="private"),
                       dict(expected_observation=dict(tick=90, sequence=0, epoch="private")),
                       dict(expected_observation=dict(tick=90, sequence="private"))):
            with self.assertRaises(ValueError):
                retain(**change)

    def test_capability_requires_the_injected_feature_and_a_matching_adapter(self):
        method, code, details = self.cases[5]
        for field in details:
            incomplete = details.copy()
            del incomplete[field]
            with self.subTest(field=field):
                self.assertFalse(all(self.score((method, code, incomplete)).values()))
        for change in (dict(requirement="unknown"), dict(requirement="hinge"), dict(lane="ichor.reference"),
                       dict(retry="physics.observe"), dict(path="backend")):
            self.assertFalse(self.score((method, code, dict(details, **change)))["context"])
        generic = "Use --endpoint PATH help to check operations and capabilities available to the current grant."
        self.assertFalse(self.score(self.cases[5], next_action=generic)["next_action"])

    def test_different_incidents_are_not_the_injected_failure(self):
        for case, change in [(3, dict(diagnostics=[dict(index=0, path="commands[0].value", code="type.invalid")])),
                             (4, dict(detail="cg-2-" + "1" * 64)), (6, dict(job_id="job-2")), (6, dict(expected="1e-6"))]:
            method, code, details = self.cases[case]
            self.assertFalse(self.score((method, code, dict(details, **change)))["context"])
