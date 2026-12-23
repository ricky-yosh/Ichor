# Agent workflow checks

Run from the repository root with Python 3 and built Ichor binaries. Set
`ICHOR_BIN_DIR` or pass `--bin-dir` to use a directory other than `build`.
Each run starts a local service in a fresh temporary directory and removes
the project on exit. No existing project or grant is needed.

```sh
python3 tools/agent-bench/bench.py
python3 tools/agent-bench/bench.py --task project-read-v1 --catalog full
python3 tools/agent-bench/bench.py --task game-2d-room-v1
python3 tools/agent-bench/bench.py --task game-3d-arena-v1 --out build/arena-captures
python3 tools/agent-bench/bench.py --task live-stale-v1
```

The default `project-stale-v1` runs the ordinary CLI. A second writer
commits a rename before the first writer submits its change. The check
requires a stale revision error with the correct changed path, a fresh
snapshot, a corrected edit, and a matching two-entry transaction log.
`project-read-v1` compares a single object with an independent snapshot.

The game tasks check a room transition or a shot past an obstacle and a
restart. Both replay the recording and compare checkpoint hashes.
`--out` creates a new private directory for each invocation. Numbered
subdirectories contain the recording and, for the arena, a hash-checked
PPM frame. The Debug-only task needs `ichor-debug` and `ichord-dev`.
It rejects a stale observation and checks one paused step.

## Manual measurements

Use `--repeat N` to request multiple fresh projects. Compare `--catalog
compact` with `--catalog full` on the same binaries and task. Compact sends
the task's method IDs. Full requests every visible method. A truncated
catalog makes the run incomplete.

The JSON report gives per-call byte counts, lexical units, recovery calls,
diagnostics, and elapsed nanoseconds. Times include CLI startup and IPC.
They exclude server startup, separate setup and verification RPCs, and
local scoring. Input counts cover JSON stdin. Output counts cover all of
stdout including encoded images. A unit is a run of ASCII letters, digits
or underscores, or one other Unicode code point. Model token costs need a
model-specific tokenizer. Percentiles use nearest rank over per-run sums.
The first failed check stops the run and returns a nonzero exit code.
The report omits raw payloads and grants.

These checks support manual investigation. Thresholds remain unset.
UI interaction, physics quality, device performance, model token costs and
release qualification need separate evidence. For a single recovery
regression check, run `python3 tests/agent-bench/smoke.py`.
