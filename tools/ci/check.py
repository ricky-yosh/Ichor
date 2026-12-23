"""Run in a fresh checkout with the pinned compiler and a private package cache."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
PLAN = json.loads((ROOT / "tools/qualification/manifest.json").read_text())
SMOKE = (
    "engine/scene/types_tests.blood", "engine/scene/transaction_tests.blood",
    "engine/input/session_tests.blood", "storage/src/database_tests.blood",
    "dev/catalog/operations_tests.blood",
)
HEADLESS_SCOPES = ("engine/", "storage/", "backend/", "cmd/", "dev/")
SCOPES = HEADLESS_SCOPES + ("editor/", "player/", "verification/", "integration/")
if (ROOT / "tools/platform/bench/package.blood").is_file():
    SCOPES += ("tools/platform/bench/",)
HEADLESS = ("ichor", "ichord", "ichor-install")
DEBUG = ("ichor-debug", "ichord-dev")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def command(path, *args, cwd=ROOT):
    print("+", *args, flush=True)
    start = time.time_ns()
    with path.open("wb") as stream:
        result = subprocess.run(args, cwd=cwd, stdout=stream,
                                stderr=None if path.suffix == ".json" else subprocess.STDOUT)
    with (path.parent / "commands.jsonl").open("a") as log:
        print(json.dumps(dict(argv=list(map(str, args)), cwd=str(cwd), output=path.name,
                              start_ns=start, end_ns=time.time_ns(), exit=result.returncode)), file=log)
    if result.returncode:
        print(path.read_text(errors="replace")[-4000:], file=sys.stderr)
        result.check_returncode()
    if path.suffix == ".json":
        return json.loads(path.read_text())


def validate_lock(text):
    # Called on the compiler's canonical output after a byte-for-byte comparison.
    entries = text.split("    LockedDep {\n")[1:]
    names = set()
    for block in entries:
        fields = dict(re.findall(r'^      (\w+): (.+)$', block, re.MULTILINE))
        name = json.loads(fields["name"])
        require(name not in names, f"duplicate lock entry {name}")
        names.add(name)
        require(fields["url"] == '"https://github.com/anomalyco/blood.git"'
                and json.loads(fields["commit"]) == PLAN["source"], f"unpinned source for {name}")
        require(re.fullmatch(r'"blake3:[0-9a-f]{64}"', fields["hash"]), f"missing integrity hash for {name}")
        if name == "verify":
            require(fields["path"] == '"pkg/verify"' and fields.get("test_only") == "true",
                    "pkg/verify must remain test-only")
    require({"verify", "bsqlite", "ui", "ui.app", "ui.desktop"} <= names, "missing required dependency")


def dependencies(out):
    lock = (ROOT / "package.lock").read_bytes()
    workspace = (ROOT / "workspace.blood").read_text()
    version = PLAN["compiler"]
    require(re.findall(r'toolchain:\s*"([^"]+)"', workspace) == [version], "unpinned workspace")
    actual = subprocess.check_output(["blood", "--version"], text=True)
    require(actual.split()[:2] == ["blood", version], "wrong compiler version")
    receipt = Path(shutil.which("blood")).resolve().parent / ".archive-sha256"
    host = f"{platform.system()} {platform.machine()}"
    require(receipt.read_text().strip() == PLAN["archives"][host], "wrong release archive")
    source = Path(os.environ["BLOOD_PKG_OFFICIAL_REPO"])
    require(source.is_absolute(), "use the absolute path to the pinned source checkout")
    revision = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
    require(revision == PLAN["source"], "unexpected Blood source checkout")
    # Resolve without an input lock. A stale hash or grant must not be silently rewritten.
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        shutil.copyfile(ROOT / "workspace.blood", root / "workspace.blood")
        for scope in SCOPES:
            (root / scope).mkdir(parents=True)
            shutil.copyfile(ROOT / scope / "package.blood", root / scope / "package.blood")
        command(out / "resolve.log", "blood", "pkg", "lock", cwd=root)
        canonical = (root / "package.lock").read_bytes()
        (out / "package.lock").write_bytes(canonical)
        require(lock == canonical, "package.lock differs from resolution against the pinned checkout")
        validate_lock(canonical.decode())
    command(out / "fetch.log", "blood", "pkg", "fetch", "--offline")


def require_fresh(result, count):
    require(count > 0 and result["ok"] and result["exit_code"] == 0
            and result["picked"] == result["executed"] == result["passed"] == count
            and all(result[k] == 0 for k in ("failed", "skipped", "cached", "refused", "omitted")),
            f"expected {count} fresh native test executions")


def require_native(result, selected):
    """Match a discovery or a fixed fixture list, including the case count for each name."""
    require_fresh(result, len(selected))
    require(len(result["choices"]) == len(selected)
            and selected == {item["name"]: item["cases"] for item in result["choices"]}, "test selection drift")
    for item in result["choices"]:
        obs = item["observation"]
        require(obs["engine"] == "native" and obs["stop"] == "Complete" and not obs["budget_reached"]
                and obs["ran"] == item["cases"] > 0 and not item["cached"],
                f"missing native result for {item['name']}")


def native_tests(out, editor, full):
    command(out / "sdk.log", sys.executable, "tests/gamecode/sync_sdk.py")
    command(out / "templates-sync.log", sys.executable, "tests/gamecode/sync_templates.py")
    check = command(out / "check.json", "blood", "check", *SCOPES, "--json")
    require(check["ok"] and not check["diagnostics"], "Blood check diagnostics")
    lint = command(out / "lint.json", "blood", "lint", *SCOPES, "--json")
    require(lint["count"] == 0 and not lint["diagnostics"], "Blood lint findings")
    targets = list(HEADLESS_SCOPES if full else SMOKE)
    if full and editor:
        targets.extend(("editor/", "player/"))
    args = ["blood", "test", *targets, "--engine", "native", "--timeout", "600" if full else "30", "--json"]
    listed = command(out / "discovery.json", "blood", "test", *targets, "--list", "--json")
    selected = {item["name"]: item["cases"] for item in listed["choices"]}
    require(listed["ok"] and listed["listed"] == len(selected) and not listed["refusals"],
            "test discovery failed")
    result = command(out / "tests.json", *args)
    require_native(result, selected)
    print(f"{len(selected)} fresh native tests passed", flush=True)


def release_files(build, editor):
    regular = HEADLESS + (("ichor-editor", "ichor-player") if editor else ())
    require({p.name for p in build.iterdir()} == set(regular + DEBUG), "unexpected build contents")
    # Negative controls keep an empty or stripped debug scan from passing unnoticed.
    require(b"debug.fault.arm" in (build / "ichord-dev").read_bytes(), "missing dev fault control")
    require(b"ichordev" in (build / "ichor-debug").read_bytes(), "missing debug CLI control")
    manifest = {}
    for name in regular:
        path = build / name
        require(path.is_file() and not path.is_symlink() and os.access(path, os.X_OK), f"bad executable {name}")
        data = path.read_bytes()
        require(data, f"empty executable {name}")
        for marker in (b"ichordev", b"ichorverify", b"ichorchecks", b"debug.fault.arm", b"debug.fault.inspect",
                       b"fault.precommit", b"debug.source.run", b"debug.source.breakpoint",
                       b"pkg/verify/", b"verify.explore_dfs", b"ICHOR_MUTANT"):
            require(marker not in data, f"{name} contains development marker {marker!r}")
        manifest[name] = hashlib.sha256(data).hexdigest()
    return manifest


def smoke(out):
    build = ROOT / "build"
    build.mkdir()
    for entry, binary in (("server", "ichord"), ("cli", "ichor")):
        command(out / (binary + ".log"), "blood", "build", "--dev",
                f"ichorcmd.{entry}.main", "-o", build / binary)
    os.environ["ICHOR_BIN_DIR"] = str(build)
    command(out / "ipc.log", sys.executable, "tests/ipc/check.py",
            "LocalIPC.test_production_raw_debug_rejection",
            "LocalIPC.test_delegation_does_not_grant_project_access")
    command(out / "launcher.log", sys.executable, "tests/launcher/check.py")


def integrations(out, editor):
    build = ROOT / "build"
    require(not build.exists(), "use a clean build directory")
    command(out / "build.log", "sh", "tools/build.sh", "dev")
    if editor:
        command(out / "editor.log", "blood", "build", "--release", "ichoreditor.main",
                "-o", "build/ichor-editor")
        command(out / "player.log", "blood", "build", "--release", "ichorplayer.main",
                "-o", "build/ichor-player")
    manifest = release_files(build, editor)
    (out / "release.json").write_text(json.dumps(manifest, indent=2) + "\n")
    os.environ["ICHOR_BIN_DIR"] = str(build)
    tests = sorted((ROOT / "tests").glob("*/check.py"))
    require({"ipc", "export", "presets", "support"} <= {p.parent.name for p in tests}, "missing integration check")
    for path in tests:
        command(out / (path.parent.name + ".log"), sys.executable, path.relative_to(ROOT))
    command(out / "workflow.log", sys.executable, "tests/launcher/workflow.py")
    command(out / "templates.log", sys.executable, "tests/playback/templates.py")
    command(out / "recordings.log", sys.executable, "tests/playback/recordings.py")
    command(out / "authored.log", sys.executable, "tests/point/authored.py")
    command(out / "import.log", sys.executable, "tests/launcher/import_assets.py")
    command(out / "restart.log", sys.executable, "storage/tests/restart.py")


def pilot(out):
    # The pilot builds fresh, isolated production and mutant trees and reruns both witnesses.
    os.environ["TMPDIR"] = str(ROOT / "build")
    try:
        command(out / "pilot.log", "sh", "verification/qualify.sh")
    finally:
        for folder in (ROOT / "build").glob("ichor-qualify.*"):
            for name in ("bin", "evidence"):
                if (folder / name).exists():
                    shutil.copytree(folder / name, out / folder.name / name)
            for record in folder.glob("db-*/test-runs/run-*.json"):
                target = out / folder.name / record.relative_to(folder)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(record, target)
    folders = list(out.glob("ichor-qualify.*"))
    require(len(folders) == 1, "missing or ambiguous pilot run")
    for phase, count in (("tests", 7), ("original", 1), ("minimized", 1)):
        records = list(folders[0].glob(f"db-{phase}/test-runs/run-*.json"))
        require(len(records) == 1, f"missing or ambiguous pilot verdict for {phase}")
        result = json.loads(records[0].read_text())
        require(result["engine"] == "native", f"pilot {phase} did not run natively")
        require_fresh(result, count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--full", action="store_true", help="opt in to long native, integration and replay checks")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    os.environ.update(BLOOD_NO_VERDICT_CACHE="1", GIT_ALLOW_PROTOCOL="file")
    os.environ.pop("BLOOD_DB", None)
    require(Path(os.environ["BLOOD_PKG_CACHE"]).is_absolute(), "package cache must be absolute")
    require(not sys.flags.optimize, "integration tests require Python assertions")
    editor = platform.system() == "Darwin"
    dependencies(out)
    native_tests(out, editor, args.full)
    if args.full:
        integrations(out, editor)
        pilot(out)
    else:
        smoke(out)
    require((ROOT / "package.lock").read_bytes() == (out / "package.lock").read_bytes(), "lock drift")


if __name__ == "__main__":
    main()
