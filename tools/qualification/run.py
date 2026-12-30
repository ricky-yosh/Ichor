"""Exercise pinned Blood in isolated workspaces. Keep the raw inputs and outputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / "manifest.json").read_text())
MAC = sys.platform == "darwin"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def require_clean_lint(report):
    # The v1 lint schema is distinct from the check command's diagnostics.
    require(isinstance(report, dict) and type(report.get("schema_version")) is int
            and report["schema_version"] == 1 and report.get("findings") == []
            and all(type(report.get(k)) is int and report[k] == 0
                    for k in ("count", "errors", "warnings", "advice")), "invalid lint report or lint findings")


def listed_names(report):
    """Blood 0.0.26 lists names only. Neither case counts nor observations are execution evidence here."""
    choices = report["choices"]
    require(report["ok"] and report["listing"] and report["exit_code"] == 0
            and isinstance(choices, list) and report["listed"] == report["picked"] == len(choices) > 0
            and report["refusals"] == []
            and all(report[k] == 0 for k in ("executed", "passed", "failed", "cached", "skipped", "refused", "omitted"))
            and all(item["cases"] == 0 and item["observation"] is None and not item["cached"]
                    and not item["refusal"] and item["name"] for item in choices), "invalid test discovery")
    names = {item["name"] for item in choices}
    require(len(names) == len(choices), "duplicate test names")
    return names


def digest(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def files(directory):
    return {str(p.relative_to(directory)): digest(p) for p in sorted(directory.rglob("*")) if p.is_file()}


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


class Run:
    def __init__(self, out, source, scratch):
        self.out, self.source, self.scratch = out, source, scratch
        self.logs = out / "logs"
        self.logs.mkdir(parents=True)
        self.gate = "setup"
        self.metrics = {}
        self.index = 0
        tools = ["blood", "clang", "git"] + ([] if MAC else ["ld.lld"])
        path = [str(Path(shutil.which(t)).parent) for t in tools if shutil.which(t)]
        self.env = {"LC_ALL": "C", "TZ": "UTC", "BLOOD_NO_VERDICT_CACHE": "1",
                    "PATH": os.pathsep.join(path + ["/usr/bin", "/bin", "/usr/sbin", "/sbin"])}
        self.reset("setup")

    def reset(self, label, package=None):
        self.cwd = self.scratch / label
        self.cwd.mkdir(exist_ok=package == "checks")
        for key in ("HOME", "TMPDIR"):
            # The compiler refuses a cache below its checkout. Keep each
            # workspace's home and scratch private, including the clean rebuild.
            folder = self.scratch / (label + "-" + key)
            folder.mkdir(exist_ok=True)
            self.env[key] = str(folder)
        if package and not (self.cwd / package).exists():
            shutil.copytree(self.out / "inputs" / package, self.cwd / package)
            members = [package]
            if package == "checks":
                members.append("pkg/verify")
                # Copy tracked files only. Upstream is read-only and its suite is never run.
                tracked = self.cmd("git", "-C", self.source, "ls-files", "pkg/verify")
                for name in tracked.splitlines():
                    target = self.cwd / name
                    target.parent.mkdir(exist_ok=True, parents=True)
                    shutil.copyfile(self.source / name, target)
            workspace = 'Workspace { members: %s, toolchain: "%s" }\n' % (json.dumps(members), PLAN["compiler"])
            (self.cwd / "workspace.blood").write_text(workspace)
            (self.out / (label + ".workspace.blood")).write_text(workspace)

    def cmd(self, *args, code=0, stdin="", cwd=None, timeout=300, disconnect=False, return_result=False):
        self.index += 1
        log = self.logs / f"{self.index:03}-{self.gate}.json"
        command = [str(a) for a in args]
        record = {"cwd": str(cwd or self.cwd), "env": self.env, "argv": command,
                  "stdin": stdin, "expected_exit": code, "started_ns": time.time_ns()}
        writer = None
        if disconnect:
            reader, writer = os.pipe()
            os.close(reader)
            record["stdout_pipe"] = "reader closed before input"
        save(log, record)
        try:
            result = subprocess.run(command, cwd=cwd or self.cwd, env=self.env, text=True,
                                    input=stdin, stdout=writer if disconnect else subprocess.PIPE,
                                    stderr=subprocess.PIPE, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            # TimeoutExpired keeps the partial streams as bytes even in text mode.
            record.update(exit=None, timeout_seconds=timeout, timed_out=True,
                          stdout=(exc.stdout or b"").decode(errors="replace"),
                          stderr=(exc.stderr or b"").decode(errors="replace"))
            raise
        except OSError as exc:
            record.update(exit=None, launch_error=str(exc))
            raise
        else:
            record.update(exit=result.returncode, stdout=result.stdout, stderr=result.stderr)
        finally:
            if disconnect:
                os.close(writer)
            record["ended_ns"] = time.time_ns()
            save(log, record)
        if disconnect:
            require(result.returncode in (1, -signal.SIGPIPE), "unexpected exit on closed response pipe")
        require(code is None or result.returncode == code,
                f"{log.name} expected exit {code}, got {result.returncode}: {result.stderr or result.stdout}")
        if return_result:
            return result
        return result.stdout if code is not None else (result.stdout or "") + result.stderr

    def test(self, names, *args, engine="native", cases=1, fail=False):
        verdict = json.loads(self.cmd("blood", "test", *args, "--engine", engine, "--json", code=int(fail)))
        require(verdict["executed"] == len(names) and verdict["failed"] == int(fail)
                and verdict["passed"] == len(names) - int(fail)
                and all(verdict[k] == 0 for k in ("skipped", "cached", "omitted", "refused"))
                and {c["name"] for c in verdict["choices"]} == set(names), "unexpected selection or verdict")
        for c in verdict["choices"]:
            obs = c["observation"]
            require(obs["engine"] == engine and obs["ran"] == cases
                    and obs["stop"] == ("Failed" if fail else "Complete"), "wrong test engine or coverage")
        return verdict

    def finish(self, *paths):
        check = json.loads(self.cmd("blood", "check", *paths, "--json"))
        require(check["ok"] and not check["diagnostics"], "check diagnostics")
        lint = json.loads(self.cmd("blood", "lint", *paths, "--json"))
        require_clean_lint(lint)

    def build(self, entry, output, *flags):
        path = self.out / output
        path.parent.mkdir(exist_ok=True, parents=True)
        self.cmd("blood", "build", entry, *flags, "-o", path)
        return path


def archive_digest(blood, target):
    marker = blood.parent / ".archive-sha256"
    require(marker.is_file(), f"missing installer checksum marker {marker}")
    archive = marker.read_text().strip()
    require(archive == PLAN["archives"][target], "wrong release archive")
    return archive


def setup(run):
    target = f"{platform.system()} {platform.machine()}"
    require(target in PLAN["targets"], f"unknown target {target}")
    version = run.cmd("blood", "--version").strip()
    blood = Path(shutil.which("blood", path=run.env["PATH"])).resolve()
    require(version.split()[1] == PLAN["compiler"], "wrong Blood version")
    require(run.cmd("git", "-C", run.source, "rev-parse", "HEAD").strip() == PLAN["source"], "wrong pkg/verify")
    run.cmd("git", "-C", run.source, "diff", "--quiet", "HEAD", "--", "pkg/verify")
    metadata = {"target": target, "os": platform.platform(), "blood": version,
                "binary": digest(blood), "clang": run.cmd("clang", "--version"),
                "linker": run.cmd("ld", "-v", code=None) if MAC else run.cmd("ld.lld", "--version"),
                "revision": run.cmd("git", "-C", ROOT, "rev-parse", "HEAD").strip(),
                "changes": run.cmd("git", "-C", ROOT, "status", "--porcelain", "--", "."),
                "python": platform.python_version()}
    metadata["archive"] = archive_digest(blood, target)
    if MAC:
        cpu = run.cmd("sysctl", "-n", "machdep.cpu.brand_string", code=None).strip()
        metadata["cpu"] = "unavailable" if cpu.startswith("sysctl:") else cpu
        metadata["sdk"] = run.cmd("xcrun", "--sdk", "macosx", "--show-sdk-path").strip()
    else:
        metadata["cpu"] = run.cmd("lscpu")
    save(run.out / "environment.json", metadata)


def diagnostics(run):
    grid = run.cwd / "boot/grid.blood"
    original = grid.read_text()
    grid.write_text(original.replace("width: u64 = 25", "width: u64 = true"))
    shutil.copyfile(grid, run.out / "bad-type.blood")
    result = json.loads(run.cmd("blood", "check", "--json", code=1))
    require(not result["ok"] and len(result["diagnostics"]) == 1 and
            all(s in result["diagnostics"][0] for s in ("type_mismatch", "boot.grid.cells", "boot/grid.blood:4:22")),
            "source diagnostic drift")
    grid.write_text(original.replace("(rows + width - 1)", "rows"))
    shutil.copyfile(grid, run.out / "bad-rounding.blood")
    case = ["boot.grid.fit"]
    plan = PLAN["controls"]
    native = run.test(case, "-k", "fit", "--seed", plan["seed"], fail=True)
    failure = native["choices"][0]["observation"]
    require(failure["seed"] == plan["seed"] and "525 < 535" in failure["detail"], "native failure drift")
    failed = run.test(case, "-k", "fit", "--seed", plan["seed"], engine="vm", fail=True)
    obs = failed["choices"][0]["observation"]
    witnesses = [(obs["original"], "525 < 535"), (obs["reduced"], "0 < 1")]
    require(obs["probes"] > 0 and obs["original"].endswith("_535") and obs["reduced"].endswith("_1"),
            "unexpected seed or reduction")
    # A plain tape can now run natively, but replaying its witness still requires the VM.
    refused = json.loads(run.cmd("blood", "test", "--replay", obs["original"], "--engine", "native", "--json", code=2))
    require(refused["refused"] == 1 and refused["executed"] == 0
            and refused["choices"][0]["refusal"] == "taped replay tests require VM execution",
            "native unexpectedly accepted taped replay")
    for broken in (True, False):
        if not broken:
            grid.write_text(original)
        for token, expected in witnesses:
            replay = run.test(case, "--replay", token, engine="vm", fail=broken)
            choice = replay["choices"][0]
            require(replay["replay"] == token and choice["replay_passed"] != broken, "unconsumed token")
            if broken:
                require(choice["observation"]["detail"] == "assertion_failed: " + expected, "failure drift")
    run.test(case, "-k", "fit", "--seeds", plan["seeds"], engine="vm", cases=100)
    run.metrics["replay"] = {"original": obs["original"], "reduced": obs["reduced"], "probes": obs["probes"]}


def binding(source, binary):
    symbols = binary.parent / (binary.name + ".dSYM")
    return {"inputs": files(source), "binary": digest(binary), "symbols": files(symbols)}


def debug(run, binary, identity):
    # A harness check before LLDB. Blood itself need not reject stale debug info.
    if identity != binding(run.cwd / "boot", binary):
        return "stale"
    if not shutil.which("lldb", path=run.env["PATH"]):
        return "missing-lldb"
    # Match the game debugger. Linux sandboxes may deny personality(2) changes.
    settings = ("-o", "settings set target.disable-aslr false") if sys.platform == "linux" else ()
    result = run.cmd("lldb", "--no-lldbinit", "--batch", *settings,
                     "-o", "breakpoint set --file grid.blood --line 6", "-o", "run 26",
                     "-o", "thread backtrace", "-o", "frame variable", "-o", "continue",
                     "--", binary, code=None, timeout=60, return_result=True)
    output = result.stdout
    if "Cannot launch" in result.stderr or "Cannot launch" in output:
        return "launch-failed"
    if result.returncode or "error:" in result.stderr or "error:" in output:
        return "lldb-failed"
    if "grid.blood:6:" not in output:
        return "unresolved"
    if "stop reason = breakpoint" not in output or "boot.grid.cells" not in output:
        return "bound-only"
    locals_output = output.partition("(lldb) frame variable")[2].partition("(lldb) continue")[0]
    if "boot.main" not in output or not any(line.strip().endswith("rows = 26") for line in locals_output.splitlines()):
        return "stack-or-locals-unavailable"
    if "exited with status = 0 " not in output:
        return "incomplete"
    return "inspected"


def package(run, label, expected):
    path = run.build("boot.main", f"packages/{label}/boot", "--release")
    require(run.cmd("./boot", PLAN["controls"]["input"], cwd=path.parent) == expected, "package output")
    require([p.name for p in path.parent.iterdir()] == ["boot"], "unexpected package files")
    manifest = {"path": path.name, "mode": oct(path.stat().st_mode & 0o777), "sha256": digest(path)}
    save(run.out / f"{label}.json", manifest)
    if MAC:
        run.cmd("xcrun", "vtool", "-show-build", path)
        run.cmd("otool", "-L", path)
    else:
        run.cmd("readelf", "-d", path)
    return manifest


def toolchain(run):
    plan = PLAN["controls"]
    for label in ("first", "clean"):
        run.reset(label, "boot")
        listed = json.loads(run.cmd("blood", "test", "--list", "--json"))
        require(listed_names(listed) == {"boot.grid.boundary", "boot.grid.fit"}, "missing test")
        run.test(["boot.grid.boundary"], "-k", "boundary")
        run.test(["boot.grid.fit"], "-k", "fit", cases=8)
        if label == "first":
            diagnostics(run)
        run.finish()
        images = {}
        identities = {}
        for variant in ("dev", "release"):
            binary = run.build("boot.main", f"symbols/{label}-{variant}", "--" + variant, "--symbols")
            require(run.cmd(binary, plan["input"]) == plan["before"], "wrong executable output")
            images[variant] = binary
            identity = binding(run.cwd / "boot", binary)
            identities[variant] = identity
            save(run.out / f"{label}-{variant}.json", identity)
            run.metrics[f"{label}-{variant}"] = debug(run, binary, identity)
        raw = package(run, label, plan["before"])
        if label == "first":
            baseline = raw
            require(debug(run, images["dev"], identities["release"]) == "stale", "accepted stale binary")
            grid = run.cwd / "boot/grid.blood"
            grid.write_text(grid.read_text().replace("width: u64 = 25", "width: u64 = 16"))
            shutil.copyfile(grid, run.out / "edited.blood")
            require(debug(run, images["release"], identities["release"]) == "stale", "accepted stale source")
            run.metrics["stale_rejections"] = ["wrong executable", "edited dependency"]
            changed = package(run, "edited", plan["after"])
            require(changed["sha256"] != raw["sha256"], "unchanged executable")
        else:
            require(raw == baseline, "clean build changed normalized package")
            run.metrics["package"] = raw


def layout(run):
    run.reset("native", "checks")
    source = run.cwd / "checks/layout_tests.blood"
    correct = source.read_text()
    source.write_text(correct.replace("    assert !slot.live && slot.releases == 1",
                                      "    assert resource.data[0].x == 5"))
    shutil.copyfile(source, run.out / "moved-resource.blood")
    try:
        verdict = json.loads(run.cmd("blood", "check", "checks/layout_tests.blood", "--json", code=1))
        require(not verdict["ok"] and any("use_after_move" in d and "resource" in d
                                          for d in verdict["diagnostics"]), "missing ownership diagnostic")
    finally:
        source.write_text(correct)
    run.test(["checks.layout"], "checks/layout_tests.blood")
    run.finish("checks/layout_tests.blood")


def foreign(run):
    library = "libprobe.dylib" if MAC else "libprobe.so"
    for kind in ("static", "dynamic"):
        run.reset(kind, "abi")
        lib = run.cwd / "abi/lib"
        lib.mkdir()
        flags = ["-mmacosx-version-min=15.0"] if MAC else []
        run.cmd("clang", "-Wall", "-Werror", *flags, "-fPIC", "-c", "abi/bridge.c", "-o", "bridge.o")
        if kind == "static":
            run.cmd("ar", "rcs", lib / "libprobe.a", "bridge.o")
        else:
            link = ["-dynamiclib", "-Wl,-install_name,@loader_path/" + library] if MAC else ["-shared"]
            run.cmd("clang", *flags, *link, "bridge.o", "-o", lib / library)
        run.finish()
        exe = run.build("bridge.main", kind + "/bridge", "--release")
        if kind == "dynamic":
            shutil.copyfile(lib / library, exe.parent / library)
        else:
            shutil.copyfile(lib / "libprobe.a", run.out / "libprobe.a")
        deps = run.cmd("otool", "-L", exe) if MAC else run.cmd("readelf", "-d", exe)
        require((library in deps) == (kind == "dynamic"), "incorrect linkage")
        launch = ["env", "LD_LIBRARY_PATH=."] if not MAC and kind == "dynamic" else []
        run.cmd(*launch, "./bridge", cwd=exe.parent)
        run.metrics[kind] = files(exe.parent)


def schedule(run):
    run.reset("native", "checks")
    run.metrics["verify"] = PLAN["source"]
    verdict = run.test(["checks.cancel", "checks.publish orders"], "checks/schedule_tests.blood", "--show-output")
    run.metrics["trace"] = next(c["observation"]["stderr"] for c in verdict["choices"]
                                if c["name"] == "checks.publish orders")
    run.finish("checks/schedule_tests.blood")


def schemas(run):
    run.reset("native", "checks")
    run.test(["checks.schema"], "checks/", "-k", "checks.schema")
    run.test(["checks.invalid fields"], "checks/", "-k", "invalid fields", "--seeds", "0:100", engine="vm", cases=100)
    run.finish("checks/schema_tests.blood")


def request(method, amount):
    return json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": {"points": amount}}) + "\n"


def call(run, folder, version, method, amount, status="ok", module="game"):
    exe = run.out / f"v{version}"
    wire = run.cmd(exe, module, stdin=request(method, amount if method == "store" else 0), cwd=folder)
    expected = {"status": status, "points": amount if status == "ok" else 0, "version": version}
    require(json.loads(wire) == {"jsonrpc": "2.0", "id": 1, "result": expected}, "wrong RPC result")
    require(not (folder / "session.lock").exists(), "leaked lock")


def modules(run):
    run.reset("modules", "host")
    folder = run.out / "restart"
    folder.mkdir()
    savefile = folder / "save.json"
    game = run.cwd / "host/game.blood"
    source = game.read_text()
    for version in (1, 2, 3):
        game.write_text(source.replace("VERSION: u64 = 1", f"VERSION: u64 = {version}"))
        run.finish("host/")
        binary = run.build("host.main", f"v{version}", "--release")
        run.metrics[str(version)] = {"source": digest(game), "binary": digest(binary)}
        if version == 1:
            call(run, folder, 1, "store", 99, "denied", "external")
            call(run, folder, 1, "store", 99, "missing-storage", "without-storage")
            require(not savefile.exists(), "unauthorized creation")
            call(run, folder, 1, "store", 41)
            require(json.loads(savefile.read_text()) == {"version": 1, "score": 41}, "wrong legacy save")
            shutil.copyfile(savefile, run.out / "v1-save.json")
        if version == 2:
            call(run, folder, 2, "inspect", 41)
            call(run, folder, 2, "migrate", 41)
            require(json.loads(savefile.read_text()) == {"version": 2, "points": 41}, "migration failed")
            call(run, folder, 2, "store", 42)
            shutil.copyfile(savefile, run.out / "v2-save.json")
        if version == 3:
            call(run, folder, 3, "store", 99, "incompatible")
            require(digest(savefile) == digest(run.out / "v2-save.json"), "bad candidate changed state")
            call(run, folder, 2, "inspect", 42)


def transport(run):
    run.reset("transport", "host")
    run.test(["host.virtual clock"], "-k", "virtual clock", engine="vm")
    run.finish()
    exe = run.build("host.main", "v1-transport", "--release")
    folder = run.out / "transport"
    folder.mkdir()
    savefile = folder / "save.json"
    run.cmd(exe, cwd=folder, stdin="{", code=2)
    require(not savefile.exists(), "malformed input persisted")
    run.cmd(exe, cwd=folder, stdin=request("store", 123), code=None, disconnect=True)
    lost = savefile.read_bytes()
    require(json.loads(lost) == {"version": 1, "score": 123}, "lost response did not persist")
    require(not (folder / "session.lock").exists(), "lost response leaked lock")
    inspect = request("inspect", 0)
    observed = json.loads(run.cmd(exe, cwd=folder, stdin=inspect))
    require(observed["result"]["points"] == 123, "restart lost state")
    with savefile.open("rb") as old:
        run.cmd(exe, cwd=folder, stdin=request("store", 8))
        require(old.read() == lost and json.loads(savefile.read_text()) == {"version": 1, "score": 8},
                "write did not replace old inode")
    savefile.chmod(0)
    try:
        run.cmd(exe, cwd=folder, stdin=request("store", 9), code=1)
    finally:
        savefile.chmod(0o600)
    require(json.loads(savefile.read_text())["score"] == 8 and list(folder.iterdir()) == [savefile],
            "permission denial changed save or left a resource")
    require(json.loads(run.cmd(exe, cwd=folder, stdin=inspect))["result"]["points"] == 8, "failed recovery")


def numeric(run):
    run.reset("numeric", "host")
    run.finish()
    for variant in ("dev", "release"):
        exe = run.build("host.numeric.main", "numeric-" + variant, "--" + variant)
        for order in ("forward", "reverse"):
            for mode in ("plain", "measured"):
                key = f"{variant}-{order}-{mode}"
                before = resource.getrusage(resource.RUSAGE_CHILDREN)
                trace = json.loads(run.cmd(exe, order, mode))
                after = resource.getrusage(resource.RUSAGE_CHILDREN)
                require(trace["order"] == ([0, 1] if order == "forward" else [1, 0]), "publication order")
                for name, seed in (("a", 7), ("b", 8)):
                    track = trace[name]
                    require(len(track["samples"]) == 64, "trace length")
                    for tick, actual in enumerate(track["samples"]):
                        expected = seed * pow(48271, (tick + 1) * 1024, 2147483647) % 2147483647 + tick
                        require(actual == expected, f"{key} {name} tick {tick}: {actual} != {expected}")
                    require((track["span_ns"] > 0) == (mode == "measured"), "instrumentation mode")
                    del track["samples"]
                trace["cpu_seconds"] = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
                require(trace["elapsed_ns"] > 0 and trace["cpu_seconds"] > 0, "missing host timings")
                run.metrics[key] = trace
            plain = run.metrics[f"{variant}-{order}-plain"]
            trace["elapsed_delta_ns"] = trace["elapsed_ns"] - plain["elapsed_ns"]


PROBES = {"setup": setup, "B-01": toolchain, "B-02": layout, "B-03": foreign, "B-04": schedule,
          "B-05": schemas, "B-06": modules, "B-07": transport, "B-08": numeric}


def attempt(run, gate, outcomes):
    requires = [] if gate == "setup" else ["setup"] if gate == "B-01" else ["B-01"]
    record = {"probe": gate, "scope": PLAN["scope"], "expected": PLAN["expected"].get(gate, []),
              "manifest": digest(run.out / "inputs/manifest.json"), "environment": "environment.json",
              "requires": requires, "started_ns": time.time_ns()}
    run.gate = gate
    run.metrics = {}
    start = run.index + 1
    if any(outcomes.get(g) != "pass" for g in requires):
        status, message = "skipped", f"unmet prerequisite {requires[0]}"
    else:
        print(f"Running {gate}", flush=True)
        try:
            PROBES[gate](run)
            status, message = "pass", ""
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
            status, message = "fail", str(exc)
            print(message, file=sys.stderr)
    record.update(outcome=status, reason=message, metrics=run.metrics, ended_ns=time.time_ns(),
                  log_range=[start, run.index] if start <= run.index else [])
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="new evidence directory")
    parser.add_argument("--blood-src", required=True, type=Path, help="pinned Blood checkout")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for p in ROOT.iterdir():
        if p.name in ("boot", "abi", "host", "checks"):
            shutil.copytree(p, out / "inputs" / p.name)
        elif p.suffix in (".py", ".json"):
            (out / "inputs").mkdir(exist_ok=True)
            shutil.copyfile(p, out / "inputs" / p.name)
    summary = {"schema": "ichor.blood-probes/v1", "command": sys.argv, "started_ns": time.time_ns(),
               "manifest": digest(out / "inputs/manifest.json"), "outcomes": {}, "retention_verified": False,
               "scope": PLAN["scope"], "target_qualification": "incomplete", "excluded": PLAN["excluded"]}
    with tempfile.TemporaryDirectory(prefix="blood-probes-", dir=out) as scratch:
        run = Run(out, args.blood_src.resolve(), Path(scratch))
        for gate in PROBES:
            record = attempt(run, gate, summary["outcomes"])
            save(out / (gate + ".json"), record)
            summary["outcomes"][gate] = record["outcome"]
    summary["ended_ns"] = time.time_ns()
    summary["artifacts"] = files(out)
    summary["environment"] = summary["artifacts"].get("environment.json")
    save(out / "summary.json", summary)
    print(summary["outcomes"])
    return int(any(status != "pass" for status in summary["outcomes"].values()))


if __name__ == "__main__":
    sys.exit(main())
