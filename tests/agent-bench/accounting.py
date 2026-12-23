"""Pure accounting, private fixture files and offline comparison. No Ichor processes."""

import base64
import copy
from pathlib import Path
import sys
import tempfile
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/agent-bench"))
import agent_report as ux
import bench
import evidence


class Accounting(unittest.TestCase):
    def test_visible_tokens(self):
        frame = base64.b64encode(b"pic").decode()
        reply = {"result": {"ppm_base64": frame, "checkpoint": {"hash": "résumé"}, "unrequested": 123}}
        counted = ux.cost("game.run", {}, reply, ["game.run"])
        self.assertEqual(counted["input_tokens"], ux.units(b'{"method":"game.run","params":{}}'))
        self.assertEqual(counted["inline_artifacts"]["ppm_base64"]["bytes"], 3)
        self.assertEqual(counted["output_tokens"], ux.units(ux.encode(reply).replace(b'"cGlj"', b'""')))
        self.assertEqual(counted["useful_tokens"], 4)  # r, é, sum, é
        self.assertEqual(reply["result"]["ppm_base64"], frame)
        rows = [{"id": "state.get", "requires": ["read", "read"]}, {"id": "unused"}]
        self.assertEqual(ux.useful({"result": {"entries": rows}}, "control.discover", ["state.get"]), 4)
        self.assertNotIn("useful_ratio", ux.totals([]))

    def test_independent_comparison(self):
        def report(variant, tokens, elapsed):
            run = dict(status="succeeded", calls=[{}], catalog_schema="schemas", catalog_revision=1,
                       provenance={"revision": 0}, metrics=dict(tokens=tokens, requests=2, elapsed_ns=elapsed))
            return dict(version=2, task="project-read-v1", catalog=variant, requested=1, tokenizer=ux.TOKENIZER,
                        allowlist=ux.ALLOWLIST, thresholds=ux.THRESHOLDS, adapter="fixture", profile="same",
                        binaries={"ichor": "build"}, fixture=bench.fixture("project-read-v1"), runs=[run],
                        report_hash=variant, **ux.summarize([run]))

        before, after = report("full", 100, 8), report("compact", 121, 4)
        result = ux.compare(before, after, ["no retained conversation"])
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["alerts"], ["token_growth"])
        self.assertEqual(result["lanes"]["elapsed_ns"]["delta"]["p95"], -4)
        self.assertIsNone(result["rates"]["diagnosis"]["delta"])
        wrong = copy.deepcopy(after)
        wrong["binaries"]["ichor"] = "changed"
        self.assertEqual(ux.compare(before, wrong, [])["status"], "incompatible")
        self.assertEqual(ux.percentiles(list(range(1, 101)))["p05"], 5)
        self.assertEqual(ux.targets(before)["succeeded"]["required"], 1)

    def test_missing_artifact_and_explicit_diagnosis(self):
        fixture = bench.fixture("game-3d-arena-v1")
        run = dict(calls=[{}], metrics={}, provenance={"revision": 0}, artifacts={"recording.json": "ok"},
                   files={"1/recording.json": "ok"}, catalog_schema="game", status="succeeded")
        report = dict(task=fixture["id"], fixture=fixture, requested=1, runs=[run])
        bench.finish(report)
        self.assertEqual(report["qualification"], "incomplete")
        self.assertIn("retained game artifacts", report["missing"])
        self.assertEqual(report["rates"]["provenance"]["count"], 0)
        code = "conflict.stale_revision"
        details = dict(expected=0, current=1, changed_paths=["scene-main/root/name"])
        error = dict(code=-32000, message=code, data=dict(code=code, details=details))
        doc = dict(operation="edit.apply", error=error, next_action="Read session.snapshot")
        self.assertFalse(ux.diagnose("edit.apply", doc, code)["target"])
        details["target"] = "project"
        self.assertTrue(all(ux.diagnose("edit.apply", doc, code).values()))
        self.assertTrue(evidence.message("edit.apply", b"{}", ux.encode(doc), doc, code))

    def test_evidence_is_exclusive_and_revalidated(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "private"
            transcript = evidence.message("state.get", b"{}", b'{"result":{}}', {"result": {}}, None)
            report = dict(raw_requested=True, registration=ux.digest(b"{}"), fixture=bench.fixture("project-read-v1"),
                          runs=[dict(files={"1/conversation.jsonl": ux.digest(transcript)})])
            with evidence.directory(root, create=True) as fd:
                evidence.write(fd, "registration.json", b"{}")
                with evidence.directory("1", fd, create=True) as sub:
                    evidence.write(sub, "conversation.jsonl", transcript)
                    with self.assertRaises(FileExistsError):
                        evidence.write(sub, "conversation.jsonl", b"replace")
                path = root / "1" / "conversation.jsonl"
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(root.stat().st_mode & 0o777, 0o700)
                self.assertFalse(evidence.gaps(fd, report))
                path.write_text("changed")
                self.assertTrue(evidence.gaps(fd, report))
            for value in ("/tmp/session/owner.grant", {"password": "test"}, {"diagnostics": ["private"]}):
                doc = {"result": value}
                with self.assertRaises(ValueError):
                    evidence.message("state.get", b"{}", ux.encode(doc), doc, None)


if __name__ == "__main__":
    unittest.main()
