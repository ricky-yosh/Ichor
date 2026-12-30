"""Exercise CI rejection paths against the checked-in lock and native verdict schema."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import DEFAULT, Mock, patch

import check
from qualification import run as qualification


class Policy(unittest.TestCase):
    def test_debug_probe(self):
        run = Mock(cwd=Path("."), env={"PATH": "/usr/bin"})
        binary = Path("boot-image")
        identity = {}
        stopped = ("stop reason = breakpoint 1.1\nboot.grid.cells(rows = 26) at grid.blood:6:5\n"
                   "boot.main\n(lldb) frame variable\n(u64) rows = 26\n(lldb) continue\n")
        complete = stopped + "Process 12 exited with status = 0 (0x00000000)\n"
        setting = "settings set target.disable-aslr false"
        with patch.object(qualification, "binding", return_value=identity), patch.object(qualification.shutil, "which"):
            for host in ("linux", "darwin"):
                with self.subTest(host=host), patch.object(sys, "platform", host):
                    run.cmd.return_value = subprocess.CompletedProcess([], 0, complete, "")
                    self.assertEqual(qualification.debug(run, binary, identity), "inspected")
                    args = run.cmd.call_args.args
                    self.assertEqual(setting in args, host == "linux")
                    if host == "linux":
                        self.assertLess(args.index(setting), args.index("run 26"))
            for code, stdout, stderr, expected in (
                (1, "", "error: Cannot launch 'boot': personality set failed", "launch-failed"),
                (1, complete, "", "lldb-failed"),
                (0, stopped, "", "incomplete"),
                (0, complete.replace("(u64) rows = 26", ""), "", "stack-or-locals-unavailable"),
                (0, "grid.blood:6:5", "", "bound-only"),
                (0, "", "", "unresolved"),
            ):
                with self.subTest(expected=expected):
                    run.cmd.return_value = subprocess.CompletedProcess([], code, stdout, stderr)
                    self.assertEqual(qualification.debug(run, binary, identity), expected)

    def test_lint_schema(self):
        clean = dict(schema_version=1, count=0, errors=0, warnings=0, advice=0, findings=[])
        check.require_clean_lint(clean)
        for key in clean:
            with self.subTest(missing=key), self.assertRaises(ValueError):
                check.require_clean_lint({k: v for k, v in clean.items() if k != key})
        for change in (dict(schema_version=2), dict(schema_version=True), dict(count=1), dict(count=False),
                       dict(errors=1), dict(warnings=1), dict(advice=1), dict(findings=[{}]),
                       dict(findings=None), dict(findings={}), dict(findings="")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.require_clean_lint({**clean, **change})

    def test_plan_and_native_cases(self):
        seeded = "ichor.playback.E2E-RUN-001 independent movement count and strict tape reproduction"
        plain = dict(name="plain", cases=0, observation=None, cached=False, refusal="")
        choices = [plain, dict(plain, name=seeded)]
        plan = dict(ok=True, listing=True, exit_code=0, listed=2, picked=2, refusals=[], choices=choices,
                    executed=0, passed=0, failed=0, skipped=0, refused=0, cached=0, omitted=0)
        with patch.object(check, "command", return_value=plan) as command:
            selected = check.discover(Path("."), "discovery", ["engine/"])
            command.assert_called_once_with(Path("discovery.json"), "blood", "test", "engine/", "--list", "--json")
        self.assertEqual(selected, {"plain": 1, seeded: 8})
        for change in (dict(listing=False), dict(executed=1), dict(refusals=["bad"]),
                       dict(choices=[plain, plain]), dict(choices=[plain, dict(choices[1], cases=8)])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.listed_names({**plan, **change})

        def native(name, cases):
            return dict(name=name, cases=cases, first=0, widths=[], cached=False,
                        observation=dict(engine="native", ran=cases, stop="Complete", budget_reached=False))

        result = dict(plan, listing=False, listed=0, passed=2, executed=2,
                      choices=[native("plain", 1), native(seeded, 8)])
        check.require_native(result, selected)
        wrong_name = seeded.replace("playback.", "playback ")
        with self.assertRaisesRegex(ValueError, "test selection drift"):
            check.require_native(dict(result, choices=[native("plain", 1), native(wrong_name, 8)]), selected)
        for change in (dict(first=1), dict(widths=[1])):
            result["choices"][1] = {**native(seeded, 8), **change}
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.require_native(result, selected)
        for cases in (0, 1, 7, 9):
            result["choices"][1] = native(seeded, cases)
            with self.subTest(cases=cases), self.assertRaises(ValueError):
                check.require_native(result, selected)

    def test_lock(self):
        lock = (check.ROOT / "package.lock").read_text()
        check.validate_lock(lock)
        for before, after in (
            (check.PLAN["source"], "0" * 40),
            ("blake3:", "invalid:"),
            ('"pkg/verify"', '"pkg/other"'),
            ('"pkg/ui/app"', '"pkg/ui"'),
            (f'"refs/tags/v{check.PLAN["compiler"]}"', '"refs/heads/main"'),
            ('version: "0.1.0"', 'version: "latest"'),
            ("test_only: true", "test_only: false"),
            ("test_only: true", ""),
        ):
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                check.validate_lock(lock.replace(before, after))

    def test_compiler_receipts(self):
        version = check.PLAN["compiler"]
        installer = (check.ROOT / "tools/ci/install.sh").read_text()
        self.assertIn(f"version={version}\n", installer)
        self.assertIn(f"commit={check.PLAN['source']}\n", installer)
        build = (check.ROOT / "tools/build.sh").read_text()
        self.assertIn(f'"blood {version} "*)', build)
        for name in ("manifest.json", "steady.json"):
            profile = json.loads((check.ROOT / "tools/platform" / name).read_text())
            self.assertEqual(profile["compiler"], version)
        recipes = (check.ROOT / "engine/content/catalog.blood").read_text()
        for host, target in (("Darwin arm64", "MacOs"), ("Linux x86_64", "Linux")):
            digest = check.PLAN["archives"][host]
            self.assertIn(f"sha={digest} ", installer)
            self.assertIn(f'.{target} => "blood-{version}-sha256:{digest}"', recipes)

    def test_release_scan(self):
        with tempfile.TemporaryDirectory() as temp:
            build = Path(temp)
            for name in check.HEADLESS + check.DEBUG:
                binary = build / name
                binary.write_bytes(b"release")
                binary.chmod(0o755)
            with self.assertRaisesRegex(ValueError, "missing dev fault"):
                check.release_files(build, False)
            (build / "ichord-dev").write_bytes(b"debug.fault.arm")
            with self.assertRaisesRegex(ValueError, "missing debug CLI"):
                check.release_files(build, False)
            (build / "ichor-debug").write_bytes(b"ichordev")
            expected = {name: hashlib.sha256(b"release").hexdigest() for name in check.HEADLESS}
            self.assertEqual(check.release_files(build, False), expected)
            for name in ("ichor-editor", "ichor-player"):
                (build / name).write_bytes(b"release")
                (build / name).chmod(0o755)
            with self.assertRaisesRegex(ValueError, "unexpected build"):
                check.release_files(build, False)
            self.assertEqual(set(check.release_files(build, True)), {*expected, "ichor-editor", "ichor-player"})
            for marker in (b"ichorchecks", b"debug.fault.arm", b"pkg/verify/", b"verify.spec",
                           b"verify.Model.", b"ICHOR_MUTANT"):
                (build / "ichor-player").write_bytes(marker)
                with self.subTest(marker=marker), self.assertRaisesRegex(ValueError, "development marker"):
                    check.release_files(build, True)

    def test_modes_build_once(self):
        stages = ("dependencies", "native_tests", "smoke", "release_build", "release_files", "integrations", "pilot")

        def resolve(out):
            (out / "package.lock").write_bytes((check.ROOT / "package.lock").read_bytes())

        for mode in ("", "--full", "--package"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp, \
                    patch.dict(os.environ, BLOOD_PKG_CACHE=temp), \
                    patch.object(sys, "argv", ["check.py", "--out", f"{temp}/out"] + ([mode] if mode else [])), \
                    patch.multiple(check, **dict.fromkeys(stages, DEFAULT)) as calls:
                calls["dependencies"].side_effect = resolve
                calls["release_files"].return_value = calls["release_build"].return_value
                check.main()
                calls["dependencies"].assert_called_once()
                self.assertEqual(calls["native_tests"].call_count, int(mode != "--package"))
                self.assertEqual(calls["smoke"].call_count, int(not mode))
                self.assertEqual(calls["release_build"].call_count, int(bool(mode)))
                self.assertEqual(calls["integrations"].call_count, int(mode == "--full"))
                self.assertEqual(calls["pilot"].call_count, int(mode == "--full"))

    def test_offscreen_requires_metal_and_propagates_failures(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(check, "command") as run, \
                patch.object(check, "metal_available") as available:
            available.return_value = False
            with patch("builtins.print"):
                check.offscreen(Path(temp))
            run.assert_not_called()
            self.assertIn("not run", (Path(temp) / "offscreen.log").read_text())
            available.return_value = True
            run.side_effect = RuntimeError("smoke failed")
            with self.assertRaisesRegex(RuntimeError, "smoke failed"):
                check.offscreen(Path(temp))


if __name__ == "__main__":
    unittest.main()
