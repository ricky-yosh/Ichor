"""Check the ordinary CLI and one isolated stale-edit recovery using built binaries."""

import json
import os
from pathlib import Path
import subprocess
import sys


root = Path(__file__).resolve().parents[2]
binaries = Path(os.environ.get("ICHOR_BIN_DIR", root / "build"))
help_text = subprocess.check_output([binaries / "ichor", "--help"], text=True)
assert "--endpoint PATH help [METHOD]" in help_text
process = subprocess.run([sys.executable, root / "tools/agent-bench/bench.py", "--bin-dir", binaries],
                         capture_output=True, text=True, timeout=90)
report = json.loads(process.stdout)
assert process.returncode == 0 and report["status"] == "succeeded", report
run, = report["runs"]
calls = run["calls"]
assert [c["exit"] for c in calls] == [0, 0, 3, 0, 0]
assert calls[2]["diagnostic"] == "conflict.stale_revision" and calls[2]["hint"]
assert [c["method"] for c in calls if c["recovery"]] == ["session.snapshot", "edit.apply"]
assert report["distributions"]["elapsed_ns"]["max"] == sum(c["elapsed_ns"] for c in calls)
assert ".grant" not in process.stdout and "idempotency_key" not in process.stdout
print("Stale edit rejected, recovery hint returned, two committed transactions confirmed.")
