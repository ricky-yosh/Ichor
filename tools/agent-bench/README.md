# Agent workflow checks

Run manually from the repository root with Python 3 and trusted local binaries
in `build`, `ICHOR_BIN_DIR` or `--bin-dir`. Each trial uses a fresh disposable
fixture. The tool accepts no project, grant or arbitrary operation.

```sh
python3 tools/agent-bench/bench.py
python3 tools/agent-bench/bench.py --task game-3d-arena-v1 --out build/arena
```

The default `project-stale-v1` checks a rejected stale rename, unchanged scene,
fresh snapshot, corrected edit and two committed transactions.
`project-read-v1` checks one object against an independent snapshot.
`live-stale-v1` uses the development binaries. The owner opens the
paused-door fixture at tick 90 before measurement. The Debug CLI pauses,
receives a stale observation rejection, refreshes and steps to tick 91.
An independent snapshot checks that the rejected step left the world
unchanged. The measurement excludes setup and independent reads.
`game-2d-room-v1` and `game-3d-arena-v1` use the existing
playback goals, manifest and replay checks. `--out` saves only game artifacts
in a new directory, including a hash-checked arena frame.

## Save and compare private evidence

```sh
python3 tools/agent-bench/bench.py --catalog full --evidence build/reference
python3 tools/agent-bench/bench.py --catalog compact --evidence build/candidate
python3 tools/agent-bench/bench.py --compare build/reference/report.json build/candidate/report.json
```

Only `--evidence` retains conversations. The new private directory contains
`registration.json` written before launch, `report.json` and one numbered
directory per successful trial. Keep the directory together and private.
`conversation.jsonl` contains measured methods, JSON stdin and CLI stdout
for the public fixture. It excludes argv, transport credentials, setup RPCs,
stderr and unexpected diagnostics. The report includes relative references
and hashes. No raw messages appear in the report.

Comparison runs offline. It checks registrations, files, task, build hashes,
required schemas, playback manifest, timing profile and accounting versions.
Session-bound catalog digests are recorded separately. Compact requests
only task methods. Full requests all visible operations. Every page counts.
Use the same machine, task, binaries and explicit `--repeat N` for both
variants. The default is one trial. A failed check stops collection.

The examples return task outcomes and an **incomplete** comparison because
the [provisional proposal](../../docs/architecture/tooling/agent-ux.md)
calls for at least 30 trials. Missing evidence is also incomplete. A
mismatched profile is incompatible. Both comparison outcomes exit 1.
A complete comparison reports `threshold_pending` and exits 0.
Task success is independent of qualification. No target has been approved.

## Read report version 2

- `ascii-word-or-single-code-point-v1` counts an ASCII letter/digit/underscore
  run or one other Unicode code point. Inputs include the method and params.
  Outputs include the CLI envelope. Both use compact sorted UTF-8 JSON.
  Structured recordings and checkpoints count. Inline base64 values become
  empty strings for counting, with encoded and decoded byte sizes reported
  separately. Byte totals for stdin and stdout retain the original payloads.
- The provisional allow-list counts distinct scalar values per declared path
  per response, ignoring JSON keys, delimiters, nulls and unrelated catalog
  entries. The useful ratio divides summed useful spans by output spans.
  An empty denominator has no ratio. These counts do not estimate model bills.
- Requests, accepted mutations and recovery are separate. Diagnosis scores
  explicit response fields, including target and legal next action.
  Missing fields get no credit even if the task recovers.
- Elapsed times include CLI startup and IPC. First useful result and recovery
  use wall intervals. Server startup and independent setup calls are excluded
  from per-call durations. Percentiles use nearest rank, including p05 for
  usefulness. Rates include counts and Wilson 95% intervals. Complete
  comparisons include 1,000 deterministic bootstrap resamples for p50, p95
  and p99 deltas. Each lane stays separate.

`blood test integration/accounting_tests.blood --engine native` checks the
scorer and private files without launching Ichor.
`blood test integration/ --tag bench --engine native --timeout 600`
exercises the default workflow against built binaries.
