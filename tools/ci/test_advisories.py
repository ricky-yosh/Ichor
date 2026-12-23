"""Offline tests for advisory coverage, blocking decisions and failure handling."""

import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import advisories as scan


class Advisories(unittest.TestCase):
    def setUp(self):
        self.log = io.StringIO()
        output = patch("sys.stdout", self.log)
        output.start()
        self.addCleanup(output.stop)

    def test_workflow_and_composite(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp).resolve() / ".github"
            workflows = folder / "workflows"
            composite = folder / "actions/blood"
            workflows.mkdir(parents=True)
            composite.mkdir(parents=True)
            pin = "a" * 40
            (workflows / "one.yaml").write_text(f"""
jobs:
  setup:
    steps:
      - uses: './.github/actions/blood'
      - uses: "actions/checkout@{pin}" # v999.0.0
""")
            action = composite / "action.yml"
            action.write_text(f"runs: {{steps: [{{uses: 'actions/cache/restore@{pin}'}}]}}")
            self.assertEqual(scan.action_pins(folder), [("actions/cache", pin), ("actions/checkout", pin)])
            action.write_text("runs: {steps: [{uses: 'actions/cache@v4'}]}")
            with self.assertRaisesRegex(ValueError, "immutable"):
                scan.action_pins(folder)
            action.unlink()
            with self.assertRaisesRegex(ValueError, "unscanned"):
                scan.action_pins(folder)

    @patch.object(scan, "action_pins", return_value=[("owner/example", "abc")])
    @patch.object(scan, "fetch")
    def test_exact_release_and_github_decisions(self, fetch, pins):
        item = dict(ghsa_id="GHSA-test", severity="high", vulnerabilities=[])
        fetch.side_effect = [
            ([dict(name="v2", commit={"sha": "abc"})], {"Link": '<https://api.github.com/tags?page=2>; rel="next"'}),
            ([dict(name="v2.1.0", commit={"sha": "abc"})], {}),
            ([item, dict(item, severity="low"), dict(item, withdrawn_at="today")], {}),
            ([dict(item, severity="low")], {}),
        ]
        self.assertEqual(list(scan.actions(None)), [True, False, True])
        for call, kind in zip(fetch.call_args_list[2:], ("reviewed", "malware")):
            query = parse_qs(urlparse(call.args[0].full_url).query)
            self.assertEqual(query["affects"], ["owner/example@2.1.0"])
            self.assertEqual(query["type"], [kind])
        fetch.side_effect = [([dict(name="v2.1.0", commit={"sha": "bad"})], {})]
        with self.assertRaisesRegex(ValueError, "no stable release"):
            list(scan.actions(None))

    @patch.object(scan, "fetch")
    def test_github_next_page_stays_on_github(self, fetch):
        fetch.return_value = ([], {"Link": '<https://example.org/?after=foo>; rel="next"'})
        with self.assertRaisesRegex(ValueError, "pagination"):
            list(scan.github("advisories"))
        fetch.assert_called_once()

    @patch.object(scan, "fetch")
    def test_osv_all_pages_unfixed_and_unrated(self, fetch):
        package = dict(name="glibc", ecosystem="Ubuntu:24.04:LTS")
        high = dict(id="ubuntu-high", severity=[dict(type="Ubuntu", score="high")])
        medium = dict(id="ubuntu-medium", severity=[dict(type="Ubuntu", score="medium")],
                      affected=[dict(package=package, ranges=[dict(events=[{"fixed": "2.3"}])])])
        fetch.side_effect = [
            (dict(vulns=[high], next_page_token="next"), {}),
            (dict(vulns=[medium, dict(id="USN")]), {}),
            (dict(vulns=[dict(id="Blood")]), {}),
            (dict(error="unavailable"), {}),
        ]
        self.assertEqual(list(scan.osv(package=package, version="2.2")), [True, False, False])
        self.assertEqual(json.loads(fetch.call_args.args[0].data)["page_token"], "next")
        self.assertIn("ubuntu-high fixed: unspecified", self.log.getvalue())
        self.assertIn("ubuntu-medium fixed: 2.3", self.log.getvalue())
        self.assertEqual(list(scan.osv(commit=scan.PLAN["source"])), [True])
        with self.assertRaisesRegex(ValueError, "invalid OSV"):
            list(scan.osv(commit=scan.PLAN["source"]))

    @patch.object(scan.platform, "freedesktop_os_release", create=True,
                  return_value={"ID": "ubuntu", "VERSION_ID": "24.04"})
    @patch.object(scan.platform, "machine", return_value="x86_64")
    @patch.object(scan.subprocess, "check_output")
    @patch.object(scan, "source_package", return_value=("glibc", "2.39-0ubuntu8.9"))
    @patch.object(scan, "osv", return_value=[])
    def test_native_closure(self, osv, source, output, *_):
        output.return_value = """linux-vdso.so.1 (0x0001)
        libc.so.6 => /lib/libc.so.6 (0x0002)
        /lib64/ld-linux-x86-64.so.2 (0x0003)
        """
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for binary in scan.HEADLESS:
                (folder / binary).touch()
            self.assertEqual(list(scan.libraries(folder)), [])
            self.assertEqual(output.call_count, 3)
            self.assertEqual(source.call_count, 2)
            osv.assert_called_once_with(package={"ecosystem": "Ubuntu:24.04:LTS", "name": "glibc"},
                                        version="2.39-0ubuntu8.9")
            output.return_value = "libc.so.6 => not found"
            with self.assertRaisesRegex(ValueError, "unresolved"):
                list(scan.libraries(folder))

    @patch.object(Path, "resolve", return_value=Path("/usr/lib/libc.so.6"))
    @patch.object(scan.subprocess, "run")
    @patch.object(scan.subprocess, "check_output", return_value="glibc 2.39-0ubuntu8.9")
    def test_dpkg_usr_merge(self, output, run, _):
        missing = subprocess.CompletedProcess([], 1)
        run.side_effect = [missing, subprocess.CompletedProcess([], 0, "libc6:amd64: /lib/libc.so.6\n")]
        self.assertEqual(scan.source_package("/lib/libc.so.6"), ("glibc", "2.39-0ubuntu8.9"))
        self.assertEqual(output.call_args.args[0][-1], "libc6:amd64")
        run.side_effect = [missing, missing]
        with self.assertRaisesRegex(ValueError, "no Ubuntu package"):
            scan.source_package("/lib/libc.so.6")


if __name__ == "__main__":
    unittest.main()
