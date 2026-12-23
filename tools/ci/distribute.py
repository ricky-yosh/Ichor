"""Create release archives or check downloaded bytes on the same native platform."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import plistlib
import shutil
import stat
import subprocess
import tarfile
import tempfile
import zipfile

from check import HEADLESS, ROOT, production_binary, require
from release import CLI, EDITOR, HOSTS, MAC, PLAYER, Release, sha256
import smoke

APPS = {EDITOR: ("editor", ("ichor-editor", "ichor", "ichord", "ichor-speech")),
        PLAYER: ("player", ("ichor-player",))}


def notices():
    compiler = Path(shutil.which("blood")).resolve().parent
    return {"LICENSE": ROOT / "LICENSE", **{f"Blood/{name}": compiler / name for name in
            ("LICENSE", "THIRD-PARTY-NOTICES.md", "UNICODE-LICENSE.txt")}}


def layout(product, status):
    """Exact paths and modes. New resources require an explicit change to the package contract."""
    if product == CLI:
        files = {name: 0o755 for name in HEADLESS}
        resources = ""
    else:
        files = {"Contents/Info.plist": 0o644, "Contents/_CodeSignature/CodeResources": 0o644}
        if status == "notarized":
            files["Contents/CodeResources"] = 0o644
        files.update({f"Contents/MacOS/{name}": 0o755 for name in APPS[product][1]})
        resources = "Contents/Resources/"
    files.update({resources + name: 0o644 for name in notices()})
    return {f"{product}/{name}": mode for name, mode in files.items()}


def copy_payload(build, stage, release, scanned):
    binaries = set(HEADLESS)
    if release.target == MAC:
        binaries.update(("ichor-editor", "ichor-player"))
    require(scanned == {name: sha256(build / name) for name in binaries},
            "build changed since the release scan")
    (stage / CLI).mkdir()
    for name in HEADLESS:
        shutil.copy(build / name, stage / CLI / name)
    for product in release.packages.values():
        destination = stage / product
        if product != CLI:
            shutil.copytree(build / product, destination, symlinks=True)
            for name in APPS[product][1]:
                if name in scanned:
                    require(sha256(destination / "Contents/MacOS" / name) == scanned[name],
                            f"unexpected bundle executable {name}")
            destination /= "Contents/Resources"
        for name, source in notices().items():
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, path)
            path.chmod(0o644)


def validate_tree(stage, release, status):
    expected = {name: mode for product in release.packages.values() for name, mode in layout(product, status).items()}
    parents = {parent for name in expected for parent in (stage / name).parents if stage in parent.parents}
    found = {}
    for path in stage.rglob("*"):
        require(not path.is_symlink(), "symlink in release")
        if path.is_dir():
            require(path in parents, "unexpected release directory")
        else:
            require(path.is_file() and path.stat().st_size > 0, "invalid release member")
            found[path.relative_to(stage).as_posix()] = stat.S_IMODE(path.stat().st_mode)
    require(found == expected, f"unexpected payload or modes: {found.items() ^ expected.items()}")
    private = [os.fsencode(p) for p in (ROOT, Path.home(), os.getenv("RUNNER_TEMP"),
                                      "/Users/runner/", "/home/runner/") if p and str(p) != "/"]
    for name, mode in expected.items():
        path = stage / name
        data = production_binary(path) if mode == 0o755 else path.read_bytes()
        require(not any(marker in data for marker in private), f"private path in {name}")
    for product in release.packages.values():
        root = stage / product
        resources = root if product == CLI else root / "Contents/Resources"
        for name, source in notices().items():
            require(sha256(resources / name) == sha256(source), f"wrong notice {name}")
        if product != CLI:
            info = plistlib.loads((root / "Contents/Info.plist").read_bytes())
            role, executables = APPS[product]
            require(info["CFBundleIdentifier"] == f"org.ichor.{role}"
                    and info["CFBundleExecutable"] == executables[0]
                    and info["CFBundleShortVersionString"] == release.version.split("-")[0],
                    f"wrong bundle metadata for {product}")


def archive(stage, path, product, status):
    files = layout(product, status)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as archive:
            for name in files:
                archive.write(stage / name, name)
    else:
        with tarfile.open(path, "x:gz") as archive:
            for name, mode in files.items():
                info = tarfile.TarInfo(name)
                info.size = (stage / name).stat().st_size
                info.mode = mode
                with (stage / name).open("rb") as file:
                    archive.addfile(info, file)


def extract(path, stage, product, status):
    # Require regular members and exact names before writing. Never follow archive links.
    expected = layout(product, status)

    def unpack(name, mode, stream):
        require(name in expected and expected.pop(name) == mode, f"unexpected member or mode: {name}")
        destination = stage / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as output:
            shutil.copyfileobj(stream, output)
        destination.chmod(mode)

    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                mode = info.external_attr >> 16
                require(stat.S_ISREG(mode), "non-file in zip")
                with archive.open(info) as stream:
                    unpack(info.filename, stat.S_IMODE(mode), stream)
    else:
        with tarfile.open(path, "r:gz") as archive:
            for info in archive:
                require(info.isfile(), "non-file in tar")
                with archive.extractfile(info) as stream:
                    unpack(info.name, info.mode, stream)
    require(not expected, f"missing release members: {sorted(expected)}")


def native_dependencies(stage, release):
    def output(*argv):
        return subprocess.check_output(argv, timeout=30, text=True)

    libraries = set()
    for path in stage.rglob("*"):
        if not path.is_file() or not os.access(path, os.X_OK):
            continue
        if release.target == MAC:
            require(output("lipo", "-archs", path).strip() == "arm64", "wrong Mach-O architecture")
            deps = [line.strip().split(" (")[0] for line in output("otool", "-L", path).splitlines()[1:]]
            require(deps and all(d.startswith(("/usr/lib/", "/System/Library/")) for d in deps),
                    f"unexpected framework dependency in {path.name}")
            libraries.update(deps)
        else:
            header = path.read_bytes()[:20]
            require(header[:6] == b"\x7fELF\x02\x01" and header[18:20] == b"\x3e\x00", "wrong ELF architecture")
            deps = output("/lib64/ld-linux-x86-64.so.2", "--list", path)
            require("not found" not in deps and "libc.so" in deps, "missing Linux library")
            libraries.update(Path(line.split()[0]).name for line in deps.splitlines() if line.strip())
    return sorted(libraries)


def build(folder, release, release_scan):
    folder.mkdir()
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        copy_payload(ROOT / "build", stage, release, json.loads(release_scan.read_text()))
        status = "unsigned"
        if release.target == MAC:
            import signing
            status = signing.sign(stage)
        validate_tree(stage, release, status)
        for name, product in release.packages.items():
            archive(stage, folder / name, product, status)
    compiler = subprocess.check_output(["blood", "--version"], text=True, timeout=15).strip()
    release.write(folder, dict(release.identity, compiler=compiler, signing=status,
                               status="candidate", packages=release.hashes(folder)))


def verify(folder, release):
    manifest = release.read(folder, "candidate")
    compiler = subprocess.check_output(["blood", "--version"], text=True, timeout=15).strip()
    require(compiler == manifest["compiler"], "verification toolchain differs from builder")
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp).resolve()
        for name, product in release.packages.items():
            extract(folder / name, stage, product, manifest["signing"])
        validate_tree(stage, release, manifest["signing"])
        libraries = native_dependencies(stage, release)
        mac = release.target == MAC
        if mac:
            import signing
            signing.verify(stage, manifest["signing"])
        results = smoke.run(stage / CLI, stage / EDITOR if mac else None, stage / PLAYER if mac else None)
    require(release.read(folder, "candidate") == manifest, "package changed during smoke")
    manifest.update(status="verified", verification=dict(sha256=manifest["packages"], smoke=results,
                                                        libraries=libraries))
    release.write(folder, manifest)
    print(json.dumps(results, indent=2))
    print(release.checksums(manifest["packages"]))
    return release.read(folder, "verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["build", "verify"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--scan", type=Path)
    args = parser.parse_args()
    host = f"{platform.system()} {platform.machine()}"
    target = next(name for name, match in HOSTS.items() if host == match)
    tag = os.environ.get("RELEASE_TAG", "")
    release = Release(target, os.environ["GITHUB_SHA"], tag, os.environ["SUITE"])
    if args.operation == "build":
        require(args.scan, "pass the release scan to the build")
        build(args.folder, release, args.scan)
    else:
        receipt = verify(args.folder, release)
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as out:
                print(f"name=verified-Ichor-{release.suffix}", file=out)
                print("signing=" + receipt["signing"], file=out)
                print("windows=" + receipt["verification"]["smoke"]["windows"], file=out)


if __name__ == "__main__":
    main()
