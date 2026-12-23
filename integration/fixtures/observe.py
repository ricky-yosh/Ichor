"""Expose narrow Python tool operations to the native test process.

One request per process. Fixtures, actions, expected results and verdicts
belong to Blood. This adapter has no engine access or test discovery.
"""
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def ci(operation, data, root):
    from ci import check
    from qualification import run

    if operation == "lock":
        return check.validate_lock(data)
    if operation == "fresh":
        return check.require_fresh(data["verdict"], data["count"])
    if operation == "native":
        return check.require_native(data["verdict"], data["selected"])
    if operation == "coverage":
        return check.require_coverage(data["selected"], check.driver_coverage(), data["groups"])
    if operation == "inventory":
        return check.parse_coverage(data)
    if operation == "archive":
        return run.archive_digest(root / "blood", data)
    if operation == "attempt":
        runner = run.Run(root, root, root)
        records = [run.attempt(runner, case["gate"], case["prior"]) for case in data]
        return {"index": runner.index, "records": records}
    if operation == "timeout":
        runner = run.Run(root, root, root)
        return runner.cmd("/bin/sh", "-c", "echo start; echo detail >&2; exec sleep 20", timeout=data)
    raise KeyError(operation)


def request(path, name):
    group, operation = name.split(".", 1)
    data = json.loads(path.read_bytes())
    if group == "ci":
        return ci(operation, data, path.parent)
    if group == "platform":
        sys.path.insert(0, str(ROOT / "tools/platform"))
        import check
        out = path.parent / "evidence"
        if operation == "owners":
            return check.owners()
        if operation == "report":
            return check.make_report(out)
        if operation == "snapshot" and data in ("a", "repeat", "b"):
            return check.package_snapshot(out / "packages" / data)
        if operation == "compare":
            return check.package_comparison(*data)
        if operation == "installation":
            return check.installation_history(data["events"], data["a"], data["b"])
    if group == "implementation":
        sys.path.insert(0, str(ROOT / "PROGRESS/tools"))
        import implementation
        if operation == "mappings":
            return implementation.mappings(data["document"], data["rows"])
        if operation == "files":
            return implementation.check_files(ROOT if data["repo"] else path.parent, data["entries"])
    if group == "agent":
        from agent_api import call
        return call(operation, data, path.parent)
    if group == "projection":
        sys.path.insert(0, str(ROOT / ".github/projections/canonical-contracts"))
        sys.path.insert(0, str(ROOT / "PROGRESS/tools"))
        from projection_api import call
        return call(operation, data, path.parent)
    raise KeyError(name)


if __name__ == "__main__":
    try:
        value = {"result": request(Path(sys.argv[1]), sys.argv[2])}
    except (ValueError, FileExistsError, AssertionError, subprocess.TimeoutExpired) as error:
        value = {"exception": type(error).__name__, "message": str(error)}
    print(json.dumps(value, allow_nan=False, separators=(",", ":")))
