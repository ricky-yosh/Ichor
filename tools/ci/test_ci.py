"""Exercise CI rejection paths against the checked-in lock and native verdict schema."""

import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import DEFAULT, patch

import check


class Policy(unittest.TestCase):
    def test_lock(self):
        lock = (check.ROOT / "package.lock").read_text()
        check.validate_lock(lock)
        for before, after in (
            (check.PLAN["source"], "0" * 40),
            ("blake3:", "invalid:"),
            ('"pkg/verify"', '"pkg/other"'),
            ('"pkg/ui/app"', '"pkg/ui"'),
            ('"refs/tags/v0.0.23"', '"refs/heads/main"'),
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
