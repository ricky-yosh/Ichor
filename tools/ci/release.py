"""Bind each candidate, verification receipt and release asset to the same run."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess

from check import PLAN, ROOT, require
import smoke

MAC = "macos-arm64"
LINUX = "linux-x86_64"
HOSTS = {MAC: "Darwin arm64", LINUX: "Linux x86_64"}
CLI = "Ichor-CLI"
EDITOR = "Ichor.app"
PLAYER = "Ichor Player.app"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def version(tag=""):
    # The backend's Build defaults and both apps must agree on the numeric version.
    source = (ROOT / "engine/support/records.blood").read_text()
    fields = source.split("pub struct Build {", 1)[1].split("}", 1)[0]
    digits = [re.findall(rf"\bpub {key}: u16 = (\d+),", fields) for key in ("major", "minor", "patch")]
    require(all(len(d) == 1 for d in digits), "missing backend Build version")
    core = ".".join(str(int(d[0])) for d in digits)
    plist = plistlib.loads((ROOT / "tools/speech/Info.plist").read_bytes())
    require(core == plist["CFBundleShortVersionString"], "backend and bundle versions differ")
    if not tag:
        return core
    # Numeric SemVer prerelease identifiers have no leading zeroes.
    identifier = r"(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)"
    require(re.fullmatch(rf"v{re.escape(core)}(?:-{identifier}(?:\.{identifier})*)?", tag),
            f"expected tag v{core} with an optional SemVer prerelease")
    return tag[1:]


class Release:
    def __init__(self, target, commit, tag="", suite="full"):
        require(re.fullmatch(r"[0-9a-f]{40}", commit), "expected a full Git commit")
        require(target in HOSTS and suite in ("full", "package"), "unknown target or suite")
        require(not tag or suite == "full", "a release requires full verification")
        self.target = target
        self.version = version(tag)
        self.suffix = f"{self.version}-{target}-{commit[:8]}"
        self.manifest = f"Ichor-{self.suffix}.json"
        self.sums = f"Ichor-{self.suffix}.sha256"
        self.packages = {f"{CLI}-{self.suffix}.tar.gz": CLI}
        if target == MAC:
            self.packages.update({f"Ichor-{self.suffix}.zip": EDITOR,
                                  f"Ichor-Player-{self.suffix}.zip": PLAYER})
        self.identity = dict(schema="ichor.application/v1", version=self.version, commit=commit,
                             target=target, architecture=target.split("-")[1], configuration="release",
                             scope="desktop and CLI" if target == MAC else "headless CLI and terminal runtime",
                             suite=suite, blood_source=PLAN["source"], archive_sha256=PLAN["archives"][HOSTS[target]],
                             lock_sha256=sha256(ROOT / "package.lock"))

    def hashes(self, folder):
        return {name: sha256(folder / name) for name in self.packages}

    def checksums(self, hashes):
        return "".join(f"{hashes[name]}  {name}\n" for name in sorted(self.packages))

    def write(self, folder, manifest):
        (folder / self.manifest).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        (folder / self.sums).write_text(self.checksums(manifest["packages"]))

    def read(self, folder, status):
        expected = {*self.packages, self.sums, self.manifest}
        files = list(folder.iterdir())
        require({p.name for p in files} == expected and all(p.is_file() and not p.is_symlink() for p in files),
                f"unexpected {self.target} artifact contents")
        manifest = json.loads((folder / self.manifest).read_text())
        require(all(manifest.get(k) == v for k, v in self.identity.items()), "build identity mismatch")
        require(manifest["status"] == status, f"expected {status} artifacts")
        require(manifest["compiler"].split()[:2] == ["blood", PLAN["compiler"]], "compiler mismatch")
        allowed = ("ad-hoc", "developer-id", "notarized") if self.target == MAC else ("unsigned",)
        require(manifest["signing"] in allowed, "invalid signing status")
        hashes = self.hashes(folder)
        require(hashes == manifest["packages"] and (folder / self.sums).read_bytes() == self.checksums(hashes).encode(),
                "archive checksum mismatch")
        if status == "verified":
            evidence = manifest["verification"]
            results = evidence.get("smoke")
            libraries = evidence.get("libraries")
            require(evidence.get("sha256") == hashes and isinstance(results, dict) and "windows" in results
                    and results == smoke.receipt(self.target == MAC, results["windows"])
                    and isinstance(libraries, list) and libraries and all(isinstance(p, str) and p for p in libraries),
                    "missing or stale verification results")
        return manifest


def collect(downloads, out, commit, tag, suite):
    """Recheck all receipts on Linux without executing anything from the archives."""
    releases = [Release(target, commit, tag, suite) for target in HOSTS]
    expected = {downloads / f"verified-Ichor-{r.suffix}" for r in releases}
    require(set(downloads.iterdir()) == expected and all(p.is_dir() and not p.is_symlink() for p in expected),
            "expected one verified download per target")
    out.mkdir()
    signing = {}
    for release in releases:
        folder = downloads / f"verified-Ichor-{release.suffix}"
        receipt = release.read(folder, "verified")
        signing[release.target] = receipt["signing"]
        for name in (*release.packages, release.sums, release.manifest):
            shutil.copyfile(folder / name, out / name)
        print(release.target, receipt["signing"], release.checksums(receipt["packages"]), sep="\n")
    return signing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", nargs=2, type=Path, metavar=("DOWNLOADS", "OUT"))
    args = parser.parse_args()
    ref = os.environ["GITHUB_REF"]
    tag = ref.removeprefix("refs/tags/") if os.environ["GITHUB_EVENT_NAME"] == "push" and ref.startswith("refs/tags/") else ""
    commit = os.environ["GITHUB_SHA"]
    if args.collect:
        signing = collect(*args.collect, commit, tag, os.environ["SUITE"])
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as out:
                print("mac_signing=" + signing[MAC], file=out)
        return
    app_version = version(tag)
    if tag:
        # A correctly shaped tag alone is insufficient to authorize release credentials.
        subprocess.run(["git", "merge-base", "--is-ancestor", commit, "refs/remotes/origin/main"], check=True)
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print(f"version={app_version}", f"prerelease={'true' if '-' in app_version else 'false'}", sep="\n", file=out)


if __name__ == "__main__":
    main()
