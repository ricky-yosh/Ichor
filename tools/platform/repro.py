"""Collect or recheck the Linux local release fixture without running a retained game."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time

from check import (HASH, PLAN, ROOT, digest, files, installed_ticks, installation_history,
                   package_comparison, require, require_native, save, staged_builds, target_snapshot)

TOOLCHAIN = json.loads((ROOT / "tools/qualification/manifest.json").read_bytes())
HEADLESS = ("ichor", "ichord", "ichor-install")

CASE = "ichorchecks.export test_release_update_and_rollback"
ARGS = ["blood", "test", "integration/export_release_tests.blood", "--engine", "native", "--timeout", "2100", "--json"]
STAGES = ("a", "repeat", "reduced", "b")
PROFILE = dict(id="ichor.linux-release-repro/v1", contracts=["QUAL-08", "CONTENT-022"], target="Linux x86_64",
               package_target="linux-x86_64-dev", package_format="ichor.linux.local.1", build="release",
               compiler=PLAN["compiler"], files=PLAN["package_files"], package_ignore=[], stages=list(STAGES),
               comparison="same lineage and immutable pins, exact staged bytes, SHA-256, lengths and modes",
               controls="remove paint root, change source and content, play installed A/B/A")


def archive_digest(blood, target):
    marker = blood.parent / ".archive-sha256"
    require(marker.is_file(), f"missing installer checksum marker {marker}")
    archive = marker.read_text().strip()
    require(archive == TOOLCHAIN["archives"][target], "wrong release archive")
    return archive


def production_binary(path):
    require(path.is_file() and not path.is_symlink() and os.access(path, os.X_OK), f"bad executable {path.name}")
    data = path.read_bytes()
    require(data, f"empty executable {path.name}")
    for marker in (b"ichordev", b"ichorverify", b"ichorchecks", b"debug.fault.arm", b"debug.fault.inspect",
                   b"fault.precommit", b"debug.source.run", b"debug.source.breakpoint",
                   b"pkg/verify/", b"verify.spec", b"verify.Model.", b"ICHOR_MUTANT"):
        require(marker not in data, f"{path.name} contains development marker {marker!r}")
    return data


def procedures():
    paths = ["package.lock", "workspace.blood", "integration/cleanup.sh", "tools/ci/check.sh",
             "tools/qualification/manifest.json", "tools/platform/check.py",
             "tools/platform/manifest.json", "tools/platform/repro.py",
             "docs/architecture/delivery/qualification-design.md", "docs/architecture/delivery/content-design.md"]
    for folder in ("integration", "tools/ci/native"):
        paths.extend(str(path.relative_to(ROOT)) for path in (ROOT / folder).glob("*.blood"))
    return {name: digest(ROOT / name) for name in paths}


def checked_revision(paths, revision=None):
    # In a colocated jj checkout HEAD can name the parent of the sources.
    # Compare actual bytes with the tree; neither index state nor git status
    # alone accounts for new, ignored or sparse input files.
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1"))

    if revision is None:
        revision = git("rev-parse", "HEAD").decode().strip()
    require(git("cat-file", "-t", revision).strip() == b"commit", "not a procedure commit")
    entries = git("ls-tree", "-rz", revision, "--", "integration", "tools/ci/native", *paths)
    tree = {}
    for row in entries.split(b"\0"):
        if not row:
            continue
        header, name = row.decode().split("\t", 1)
        if name in paths or (Path(name).parent in (Path("integration"), Path("tools/ci/native")) and name.endswith(".blood")):
            mode, kind, oid = header.split()
            require(kind == "blob" and mode in ("100644", "100755"), "unexpected procedure type")
            tree[name] = oid
    blobs = git("hash-object", "--no-filters", "--", *paths).decode().splitlines()
    require(len(blobs) == len(paths) and tree == dict(zip(paths, blobs)), "procedures differ from Git revision")
    return revision


def collect(out, build):
    require(f"{platform.system()} {platform.machine()}" == PROFILE["target"], "requires Linux x86_64")
    compiler = Path(shutil.which("blood") or "blood").resolve()
    version = subprocess.check_output([compiler, "--version"], text=True).strip()
    require(version.split()[:2] == ["blood", PROFILE["compiler"]], "wrong compiler")
    binaries = {name: digest(build / name) for name in HEADLESS}
    inputs = procedures()
    registration = dict(profile=PROFILE, command=ARGS, compiler=version, compiler_digest=digest(compiler),
                        archive=archive_digest(compiler, PROFILE["target"]), binaries=binaries,
                        procedures=inputs, os=platform.platform(), python=platform.python_version(),
                        revision=checked_revision(inputs),
                        started_ns=time.time_ns())
    save(out / "registration.json", registration)
    env = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1", ICHOR_BIN_DIR=str(build), ICHOR_DELIVERY_OUT=str(out))
    # Preserve the verdict and recheck retained stages even after a failed run.
    started = time.time_ns()
    with (out / "native.json").open("xb") as stream, (out / "native.stderr").open("xb") as errors:
        result = subprocess.run(ARGS, cwd=ROOT, env=env, stdout=stream, stderr=errors)
    knobs = ("BLOOD_JOBS", "BLOOD_NO_VERDICT_CACHE", "ICHOR_REQUIRE_SOURCE_DEBUG")
    record = dict(argv=ARGS, cwd=str(ROOT), output="native.json", env={k: env[k] for k in knobs if k in env},
                  start_ns=started, end_ns=time.time_ns(), exit=result.returncode)
    (out / "commands.jsonl").write_text(json.dumps(record) + "\n")
    require(procedures() == inputs and registration["revision"] == checked_revision(inputs),
            "procedure changed during test")
    require(binaries == {name: digest(build / name) for name in HEADLESS}
            and digest(compiler) == registration["compiler_digest"],
            "executables changed during test")


def closure(folder, key, manifest):
    bundle = json.loads((folder / "content.json").read_bytes())
    roots = ["scene-main"] if key == "reduced" else ["paint", "scene-main"]
    if key == "b":
        roots.insert(0, "binding.victory")
    if (manifest["roots"] != roots or bundle["stale"] is not False or bundle["target"] != PROFILE["package_target"]
            or any(bundle[k] != manifest[k] for k in ("roots", "project_snapshot", "content_generation"))):
        raise AssertionError(f"{key} content pins or roots disagree")
    products = bundle["products"]
    expected = sorted(roots + (["chime"] if key == "b" else []))
    if sorted(p["asset_id"] for p in products) != expected or len(manifest["products"]) != len(products):
        raise AssertionError(f"{key} unexpected product closure")
    for item, entry in zip(products, manifest["products"]):
        recipe = item["recipe"]
        env = recipe["environment"]
        require(env["target"] == PROFILE["package_target"] and env["toolchain"] ==
                f'blood-{PROFILE["compiler"]}-sha256:{TOOLCHAIN["archives"][PROFILE["target"]]}',
                "import target or toolchain drift")
        content_hash = hashlib.sha256(bytes(item["data"])).hexdigest()
        if (any(item[k] != entry[k] for k in ("asset_id", "kind", "recipe"))
                or entry["hash"] != content_hash or item["product_hash"] != content_hash):
            raise AssertionError(f"{key} cooked product or recipe mismatch")
    if ("Swatch" in (folder / "NOTICE.txt").read_text()) != (key != "reduced"):
        raise AssertionError(f"{key} texture notice mismatch")


def verify_stage(folder, snapshot, log, i, compiled, registration, lineage):
    receipt = log[i]
    key = receipt["key"]
    manifest, hashes = snapshot
    build = manifest["build"]
    source = receipt["source"]
    require(receipt["project_lineage"] == lineage == manifest["project_lineage"]
            and source["source_digest"] == source["disk_digest"] == build["source_digest"]
            and source["project_revision"] == compiled["params"]["expected_revision"]
            and source["project_id"] == build["project_id"] and HASH.fullmatch("sha256:" + build["source_digest"])
            and compiled["event"] == "rpc" and compiled["result"] == build
            and build["toolchain"] == registration["compiler"]
            and "sha256:" + build["toolchain_digest"] == registration["compiler_digest"]
            and all(compiled["params"][k] == build[k] for k in ("project_id", "profile", "source_digest",
                                                                 "content_generation")),
            f"{key} compiler or project inputs disagree")
    prepared = log[i - 1]
    params = prepared["params"]
    job = receipt["job_id"]
    require(log.index(compiled) < i - 1 and prepared["event"] == "rpc" and prepared["method"] == "export.prepare"
            and prepared["result"]["job_id"] == job and prepared["result"]["status"] == "running"
            and prepared["result"]["package_hash"] == "" and params["idempotency_key"] == key
            and params["current_only"] is True and params["project_id"] == build["project_id"]
            and params["build_digest"] == build["build_digest"] and sorted(params["roots"]) == manifest["roots"]
            and all(params[k] == manifest[k] for k in ("revision", "project_snapshot", "content_generation")),
            f"{key} missing matching prepublication request")
    if key == "a":
        denied = log[i + 1]
        require(denied["method"] == "export.publish" and denied["error"] == "capability.denied"
                and denied["params"] == {"job_id": job}, "missing denied publication")
    published = log[i + (2 if key == "a" else 1)]
    require(published["event"] == "rpc" and published["method"] == "export.publish"
            and published["params"] == {"job_id": job} and published["result"]["job_id"] == job
            and published["result"]["status"] == "succeeded" and published["result"]["freshness"] == "current",
            f"{key} missing publication")
    observed = {name: dict(hash=h, bytes=size, mode=mode) for name, (h, size, mode) in hashes.items()}
    identity = hashes["manifest.json"][0]
    if (receipt["files"] != observed or receipt["package_hash"] != identity
            or published["result"]["manifest"] != manifest or published["result"]["package_hash"] != identity
            or any(info["mode"] != (0o700 if name == "game" else 0o600) for name, info in observed.items())):
        raise AssertionError(f"{key} stage, retained files and published manifest disagree")
    closure(folder, key, manifest)
    data = production_binary(folder / "game")
    if data[:6] != b"\x7fELF\x02\x01" or data[18:20] != b"\x3e\x00":
        raise AssertionError(f"{key} wrong ELF architecture")
    return identity


def verify_stages(root, log, registration):
    snapshots = {}
    for key in STAGES:
        folder = root / key
        snapshots[key] = target_snapshot(folder, PROFILE["package_format"], PROFILE["package_target"])
        if key == "repeat":
            first, repeat = snapshots["a"], snapshots[key]
            require(first[0]["project_lineage"] == repeat[0]["project_lineage"], "project lineage drift")
            require(not any((root / "a" / name).samefile(folder / name) for name in PROFILE["files"]),
                    "a retained stage aliases the repeat")
            comparison = package_comparison(first, repeat)
            require(comparison != "incomplete", "different export inputs")
            if comparison != "pass" or any((root / "a" / name).read_bytes() != (folder / name).read_bytes()
                                           for name in PROFILE["files"]):
                raise AssertionError("repeated stage differs before publication")

    builds = staged_builds(log)
    require(sum(row.get("method") == "code.build" for row in log) == 3, "unexpected build count")
    require(dict(builds[0]["params"], idempotency_key="build-repeat") == builds[1]["params"],
            "repeated compiler inputs differ")
    stages = [(i, row) for i, row in enumerate(log) if row["event"] == "stage"]
    require([row["key"] for _, row in stages] == list(STAGES)
            and all(HASH.fullmatch("sha256:" + row["stage_id"]) for _, row in stages)
            and all(len({row[field] for _, row in stages}) == len(STAGES) for field in ("stage_id", "job_id")),
            "missing, reused or unordered stage receipts")
    require(stages[0][0] < log.index(builds[1]) < stages[1][0] and stages[2][0] < log.index(builds[2]),
            "incorrect compiler and stage order")
    lineage = snapshots["a"][0]["project_lineage"]
    require(HASH.fullmatch("sha256:" + lineage), "missing project lineage")
    packages = {}
    for (index, receipt), compiled in zip(stages, [builds[0], builds[1], builds[1], builds[2]]):
        key = receipt["key"]
        packages[key] = verify_stage(root / key, snapshots[key], log, index, compiled, registration, lineage)
    first, reduced, changed = (snapshots[key][0] for key in ("a", "reduced", "b"))
    require(all(first[k] == reduced[k] for k in ("revision", "build", "project_snapshot", "content_generation")),
            "removing paint changed other inputs")
    require(len(set(packages.values())) == 3 and first["build"]["source_digest"] != changed["build"]["source_digest"]
            and first["build"]["build_digest"] != changed["build"]["build_digest"]
            and first["content_generation"] != changed["content_generation"], "missing changed input control")
    installed_ticks(log, packages["a"], packages["b"])
    require(installation_history(log, packages["a"], packages["b"]), "missing installed release history")
    return packages


def evaluate(out):
    require(not any(p.is_symlink() for p in out.rglob("*")), "evidence must not contain links")
    registration = json.loads((out / "registration.json").read_bytes())
    require(registration["profile"] == PROFILE and registration["command"] == ARGS
            and registration["archive"] == TOOLCHAIN["archives"][PROFILE["target"]]
            and HASH.fullmatch(registration["compiler_digest"])
            and registration["compiler"].split()[:2] == ["blood", PROFILE["compiler"]]
            and isinstance(registration["revision"], str) and len(registration["revision"]) == 40
            and all(char in "0123456789abcdef" for char in registration["revision"])
            and registration["procedures"] == procedures()
            and all(HASH.fullmatch(registration["binaries"][name]) for name in HEADLESS),
            "missing or changed release registration")
    checked_revision(registration["procedures"], registration["revision"])
    root = out / "release"
    log = [json.loads(line) for line in (root / "delivery.jsonl").read_text().splitlines()]
    packages = verify_stages(root, log, registration)
    run = json.loads((out / "commands.jsonl").read_bytes())
    require(run["argv"] == ARGS and run["exit"] == 0 and run["env"]["BLOOD_NO_VERDICT_CACHE"] == "1",
            "missing fresh run")
    require_native(json.loads((out / "native.json").read_bytes()), {CASE: 1})
    artifacts = files(out)
    artifacts.pop("summary.json", None)
    return dict(outcome="pass", packages=packages, profile=PROFILE["id"], artifacts=artifacts,
                qualification="incomplete", publication_allowed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    out = (args.out or args.check).resolve()
    if args.out:
        out.mkdir(mode=0o700, parents=True, exist_ok=False)
    try:
        if args.out:
            collect(out, args.build.resolve())
        report = evaluate(out)
        if args.check:
            require(report == json.loads((out / "summary.json").read_bytes()), "changed evidence")
    except AssertionError as error:
        report = dict(outcome="fail", error=str(error))
    except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.SubprocessError) as error:
        report = dict(outcome="incomplete", error=str(error))
    if args.out:
        save(out / "summary.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "artifacts"}))
    return {"pass": 0, "fail": 1}.get(report["outcome"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
