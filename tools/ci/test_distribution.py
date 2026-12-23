"""Negative controls for exact release promotion and safe extraction, on either host."""

import io
from pathlib import Path
import stat
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import distribute
import smoke
from release import CLI, EDITOR, HOSTS, LINUX, MAC, PLAN, Release, collect, version


class Distribution(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.commit = "a" * 40
        self.tag = "v" + version() + "-beta.1"

    def test_version_and_tag(self):
        stable = "v" + version()
        self.assertEqual(version(stable), stable[1:])
        self.assertEqual(version(self.tag), self.tag[1:])
        for tag in ("v99.99.99", "v1", stable + "-rc.01", stable + "-", stable + "-rc..2",
                    stable + "/x", stable + "\n", stable + "-$(date)", stable + "-rc/1"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                version(tag)
        with self.assertRaisesRegex(ValueError, "requires full"):
            Release(MAC, self.commit, self.tag, "package")

    def fixture(self, target):
        release = Release(target, self.commit, self.tag)
        folder = self.root / f"verified-Ichor-{release.suffix}"
        folder.mkdir()
        for name in release.packages:
            (folder / name).write_bytes(name.encode())
        hashes = release.hashes(folder)
        manifest = dict(release.identity, signing="unsigned" if target == LINUX else "ad-hoc",
                        compiler=f"blood {PLAN['compiler']}", status="verified", packages=hashes,
                        verification=dict(sha256=hashes, libraries=["libc"],
                                          smoke=smoke.receipt(target == MAC,
                                                              "not run (no-console)" if target == MAC else "not run")))
        release.write(folder, manifest)
        return release, folder, manifest

    def test_collect_exact_packages_only(self):
        expected = {}
        for target in HOSTS:
            release, folder, manifest = self.fixture(target)
            self.assertEqual(release.read(folder, "verified"), manifest)
            expected.update({p.name: p.read_bytes() for p in folder.iterdir()})
        out = self.root / "release"
        with patch("builtins.print"):
            collect(self.root, out, self.commit, self.tag, "full")
        self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, expected)
        self.assertEqual(sum(name.endswith(".zip") for name in expected), 2)
        self.assertEqual(sum(name.endswith(".tar.gz") for name in expected), 2)

    def test_promotion_requires_both_targets_and_exact_smoke_scope(self):
        release, folder, manifest = self.fixture(MAC)
        with self.assertRaisesRegex(ValueError, "one verified download per target"):
            collect(self.root, self.root / "release", self.commit, self.tag, "full")
        evidence = manifest["verification"]
        for change in (dict(libraries=[]), dict(smoke=dict(evidence["smoke"], starter="failed")),
                       dict(smoke=dict(evidence["smoke"], examples=["shooter"])),
                       dict(smoke=dict(evidence["smoke"], manual_qa="passed"))):
            release.write(folder, dict(manifest, verification=dict(evidence, **change)))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "verification results"):
                release.read(folder, "verified")

    def test_unverified_changed_or_mismatched_assets_never_promote(self):
        release, folder, manifest = self.fixture(LINUX)
        for change in (dict(status="candidate"), dict(commit="a" * 8 + "b" * 32), dict(suite="package"),
                       dict(signing="notarized"), dict(target=MAC), dict(compiler="blood unpinned"),
                       dict(verification=dict(sha256={}, smoke=True)), dict(verification=dict(
                           sha256=manifest["packages"], smoke={})), dict(lock_sha256="0" * 64)):
            release.write(folder, dict(manifest, **change))
            with self.subTest(change=change), self.assertRaises(ValueError):
                release.read(folder, "verified")
        release.write(folder, manifest)
        (folder / release.sums).write_text("")
        with self.assertRaisesRegex(ValueError, "checksum"):
            release.read(folder, "verified")
        release.write(folder, manifest)
        (folder / next(iter(release.packages))).write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "checksum"):
            release.read(folder, "verified")
        (folder / "debug").touch()
        with self.assertRaisesRegex(ValueError, "contents"):
            release.read(folder, "verified")

    def test_safe_archive_roundtrip_and_permissions(self):
        for product, suffix in ((CLI, ".tar.gz"), (EDITOR, ".zip")):
            with self.subTest(product=product), patch("distribute.notices", return_value={"LICENSE": None}):
                archive = self.root / ("product" + suffix)
                target = self.root / ("target" + suffix)
                files = distribute.layout(product, "ad-hoc")
                for name, mode in files.items():
                    member = self.root / name
                    member.parent.mkdir(parents=True, exist_ok=True)
                    member.write_text(name)
                    member.chmod(mode)
                distribute.archive(self.root, archive, product, "ad-hoc")
                distribute.extract(archive, target, product, "ad-hoc")
                for name, mode in files.items():
                    self.assertEqual((target / name).read_text(), name)
                    self.assertEqual(stat.S_IMODE((target / name).stat().st_mode), mode)

    @patch("distribute.notices", return_value={})
    def test_traversal_symlink_missing_and_nonexecutable_members_fail(self, _):
        for name, mode, kind in (("../escape", 0o755, tarfile.REGTYPE), (f"{CLI}/ichor", 0o644, tarfile.REGTYPE),
                                 (f"{CLI}/ichor", 0o755, tarfile.SYMTYPE), (f"{CLI}/ichor", 0o755, tarfile.REGTYPE)):
            archive = self.root / "bad.tar.gz"
            with tarfile.open(archive, "w:gz") as pack:
                info = tarfile.TarInfo(name)
                info.size, info.mode, info.type = 1, mode, kind
                pack.addfile(info, io.BytesIO(b"x"))
            with self.subTest(name=name, mode=mode, kind=kind), self.assertRaises(ValueError):
                distribute.extract(archive, self.root / "payload", CLI, "unsigned")
        self.assertFalse((self.root / "escape").exists())
        archive = self.root / "bad.zip"
        with zipfile.ZipFile(archive, "w") as pack:
            link = zipfile.ZipInfo(f"{EDITOR}/Contents/MacOS/ichor-editor")
            link.external_attr = (stat.S_IFLNK | 0o755) << 16
            pack.writestr(link, "../../escape")
        with self.assertRaisesRegex(ValueError, "non-file"):
            distribute.extract(archive, self.root / "payload", EDITOR, "ad-hoc")


if __name__ == "__main__":
    unittest.main()
