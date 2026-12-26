"""Collect local observations using the pinned Blood and delivery harnesses."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

from check import make_report, owners, ROOT, PLAN, TIMINGS, digest, save, files
from ci.check import require_native
from qualification.run import Run


def collect_delivery(run, build, folder):
    """Keep independent test processes and assemble their traces in fixture order."""
    cases = {
        "scene": "ichorchecks.export test_installed_scene_and_saved_query",
        "missing": "ichorchecks.platform test_missing_requirements",
        "release": "ichorchecks.export test_release_update_and_rollback",
    }
    run.gate = "delivery"
    folder.mkdir(mode=0o700)
    previous = run.env
    # Run isolates HOME. Receipts are keyed by the package fetch URL, so
    # match the workspace build's cache and any pinned local source mirror.
    xdg = Path(os.environ.get("XDG_CACHE_HOME", ""))
    base = (xdg if xdg.is_absolute() else Path.home() / ".cache") / "blood"
    cache = Path(os.environ.get("BLOOD_CACHE_DIR") or base) / "v1/pkgs"
    packages = Path(os.environ.get("BLOOD_PKG_CACHE") or cache).resolve()
    env = dict(previous, ICHOR_BIN_DIR=str(build.resolve()), ICHOR_DELIVERY_OUT=str(folder.resolve()),
               BLOOD_PKG_CACHE=str(packages), GIT_ALLOW_PROTOCOL="file")
    if mirror := os.environ.get("BLOOD_PKG_OFFICIAL_REPO"):
        if not Path(mirror).is_absolute():
            raise ValueError("use an absolute path for the local Blood source mirror")
        env["BLOOD_PKG_OFFICIAL_REPO"] = mirror
    run.env = env
    try:
        result = json.loads(run.cmd("blood", "test", *cases.values(), "--engine", "native",
                                    "--timeout", "420", "--json", cwd=ROOT, timeout=900))
    finally:
        run.env = previous
    require_native(result, dict.fromkeys(cases.values(), 1))
    with (folder / "delivery.jsonl").open("xb") as merged:
        for lane in cases:
            with (folder / lane / "delivery.jsonl").open("rb") as stream:
                shutil.copyfileobj(stream, merged)
    for stage in ("a", "repeat", "b"):
        (folder / "release" / stage).rename(folder / stage)


def probe_receipt(probes, compiler):
    summary = json.loads((probes / "summary.json").read_bytes())
    items = files(probes)
    fingerprint = items.pop("summary.json")
    if (summary["schema"] != "ichor.blood-probes/v1" or items != summary["artifacts"]
            or summary["manifest"] != digest(ROOT / "tools/qualification/manifest.json")
            or items["inputs/manifest.json"] != summary["manifest"]
            or items["environment.json"] != summary["environment"]):
        raise ValueError("missing or stale probe inputs or artifacts")
    env = json.loads((probes / "environment.json").read_bytes())
    if env["target"] != PLAN["target"] or env["binary"] != compiler:
        raise ValueError("probe target or compiler mismatch")
    for key in ["setup"] + [f"B-{i:02}" for i in range(1, 9)]:
        item = json.loads((probes / (key + ".json")).read_bytes())
        if (key != item["probe"] or summary["outcomes"][key] != item["outcome"]
                or item["manifest"] != summary["manifest"]):
            raise ValueError(f"inconsistent {key} probe")
    return {"source": str(probes), "summary": fingerprint, "verified_files": len(items),
            "local_only": summary["outcomes"], "target_qualification": "incomplete"}


def collect(args, out, scratch):
    run = Run(out, ROOT, scratch)
    run.env["PYTHONDONTWRITEBYTECODE"] = "1"
    build = args.build.resolve()
    binaries = {name: build / name for name in ("ichor", "ichord", "ichor-install", "ichor-bench")}
    blood = Path(shutil.which("blood") or "blood").resolve()
    machine = f"{platform.system()} {platform.machine()}"
    if machine != PLAN["target"]:
        raise ValueError(f"local fixture requires {PLAN['target']}, got {machine}")
    version = run.cmd("blood", "--version").strip()
    if version.split()[1] != PLAN["compiler"]:
        raise ValueError(f"requires Blood {PLAN['compiler']}, got {version}")
    chip = run.cmd("/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string", code=None).strip()
    if not chip.startswith("Apple "):
        chip = None
    env = {"target": machine, "os": platform.platform(), "device": chip, "driver": "CPU software only",
           "compiler": version, "compiler_digest": digest(blood), "python": platform.python_version(),
           "locale": run.env["LC_ALL"], "timezone": run.env["TZ"],
           "resolution_ns": round(time.clock_getres(time.CLOCK_UPTIME_RAW) * 1e9)}
    env["timing_lanes"] = {key: dict(PLAN["clock"], resolution_ns=env["resolution_ns"], device=chip)
                           for key in TIMINGS + ("physics_ns",)}
    inputs = [ROOT / "workspace.blood", ROOT / "package.lock", ROOT / "tools/ci/check.py",
              ROOT / "integration/cleanup.sh", *(ROOT / "integration").glob("*.blood"),
              ROOT / "tools/qualification/run.py", *Path(__file__).parent.glob("*.py"),
              *Path(__file__).parent.glob("bench/*.blood")]
    registration = {"profile": PLAN, "owners": owners(), "env": env, "binaries": {k: digest(p) for k, p in binaries.items()},
                    "collector_revision": run.cmd("git", "-C", ROOT, "rev-parse", "HEAD").strip(),
                    "procedures": {str(p.resolve().relative_to(ROOT)): digest(p) for p in inputs},
                    "command": sys.argv, "started_ns": time.time_ns()}
    save(out / "registration.json", registration)
    if args.probes:
        try:
            receipt = probe_receipt(args.probes.resolve(), env["compiler_digest"])
        except (OSError, KeyError, ValueError) as error:
            receipt = {"error": str(error)}
        save(out / "probes.json", receipt)

    def attempt(name, *command):
        run.gate = name
        try:
            result = run.cmd(*command, timeout=420)
            save(out / (name + ".json"), json.loads(result))
        except (ValueError, OSError, subprocess.TimeoutExpired) as error:
            save(out / (name + ".error.json"), {"error": str(error)})

    bench = binaries["ichor-bench"]
    attempt("lifecycle", bench, "lifecycle")
    sampling = PLAN["sampling"]
    for fixture in PLAN["fixtures"]:
        for mode in sampling["modes"]:
            plan = {"request": fixture["request"], "mode": mode, "warmup": sampling["warmup"],
                    "repeats": sampling["repeats"]}
            attempt(f"{fixture['id']}-{mode}", bench, json.dumps(plan))
    try:
        collect_delivery(run, build, out / "packages")
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as error:
        save(out / "delivery.error.json", {"error": str(error)})
    if registration["binaries"] != {k: digest(p) for k, p in binaries.items()}:
        raise ValueError("build changed during collection")
    for case in ("a", "b"):
        game = out / "packages" / case / "game"
        if game.is_file() and not game.is_symlink():
            run.gate = "links-" + case
            text = run.cmd("/usr/bin/otool", "-L", game)
            save(out / (run.gate + ".json"), text.splitlines()[1:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--probes", type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="ichor-platform-") as temp:
        try:
            collect(args, out, Path(temp))
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            save(out / "setup.error.json", {"error": str(error)})
    report = make_report(out)
    save(out / "summary.json", report)
    print(json.dumps(report["outcomes"], sort_keys=True))
    print("Target qualification:", report["qualification"])
    return int(report["qualification"] == "failed" or bool(report["errors"]) or "error" in (report["prerequisites"] or {}))


if __name__ == "__main__":
    sys.exit(main())
