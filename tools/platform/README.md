# Local platform observations

The main collector runs on macOS arm64. Linux x86-64 has separate checks
for [release reproducibility](#linux-release-reproducibility) and
[interruption and memory](#linux-headless-regression). The collector exercises the headless
game packages and the engine's software adapters separately. It grants
no shipping profile, performance budget, portability claim or publication
approval. The owner definitions are
[QUAL-01 through QUAL-09](../../docs/architecture/delivery/qualification-design.md)
and [PERF-01 through PERF-06](../../docs/architecture/performance-design.md).

## Manual beta checks

Use a disposable project to play the room and arena, check live audio,
interrupt and resume the app and reopen the saved project. Check the
packaged game on the intended device. Record rendering, input, display,
audio and recovery issues with the exact build. The optional collector
below is separate from that hands-on beta check.

## Run

Use [Blood 0.0.26](../../docs/research/blood-setup.md) and an ordinary
account that can create local UNIX sockets. The only service connections
are to temporary test authorities. Start with a fresh evidence directory.
Keep it private because the logs include local paths and device details.

```sh
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_NO_VERDICT_CACHE=1
blood test tools/platform/bench --engine native
blood check tools/platform/bench
blood lint tools/platform/bench
sh tools/build.sh
blood build --release ichorbench.main -o build/ichor-bench
tools=$(mktemp -d)
sh tools/ci/build-tools.sh "$tools" ichorplatform
export ICHOR_PLATFORM_CHECK="$tools/ichorplatform"
export ICHOR_PLATFORM_EVIDENCE="$PWD/build/platform-evidence"
"$ICHOR_PLATFORM_CHECK" collect --out "$ICHOR_PLATFORM_EVIDENCE"
blood test integration/ --tag platform --engine native --timeout 2100
"$ICHOR_PLATFORM_CHECK" check "$ICHOR_PLATFORM_EVIDENCE"
```

For an independent comparison, run
`python3 tests/platform/test_check.py "$ICHOR_PLATFORM_EVIDENCE"` on the same
input. Each suite exercises 14 controls on private copies. CI runs the
[Blood collector](native/collect.blood) and
[native controls](../../integration/platform_report_tests.blood).

The collector accepts `--build DIRECTORY` with these four binaries from
the intended revision. It still runs native tests from this checkout.
Keep the matching lock and populated Blood package cache available.
When using a local mirror, set the same absolute `BLOOD_PKG_OFFICIAL_REPO`
and `BLOOD_PKG_CACHE` used to fetch the packages. The collector runs with
a private home and local Git transport only.
To include prerequisites, append `--probes "$work/evidence"` to the
collector command. The directory must contain the unmodified
[Blood probe run](../../PROGRESS/blood-runs.md). The collector checks its
recorded files, target, compiler and outcomes. It retains a receipt, so
keep the original probe directory too. Omitting it leaves prerequisites
unmeasured.

The collector returns zero when it collected the local fixture without
errors. The offline checker returns 1 for a recorded contradiction and
2 for incomplete or changed evidence. **Expect 2 for this profile.**
Check the output before treating any attempt as evidence. Each
`summary.json` lists the measured assertions and outcomes, local
artifacts and hashes, exclusions and blockers. These are local observations
under `ichor.platform-observations/v1`. They cannot promote the registry.
A checksum detects changes to the retained files and provides no independent
build provenance or durable storage guarantee.

## Scope

The [plan](manifest.json) names both scripted games, inputs, sampling
policy, owner checks and explicit exclusions. The collector writes
`registration.json` before running the fixtures. It records the checkout,
runner hashes, actual binary hashes, environment and timing resolution.
The collector rechecks the revision, procedure files and executables during
the run. Offline checks validate the registered identities and retained
hashes without requiring the original checkout to be active.
Archive attempts separately, including failed runs. A changed owner or
plan requires a fresh run.

- Each game runs in three fresh processes. A process retains its warmup,
  then records five measured repetitions. The report separates native,
  opt-in recording capture and neural-to-spatial fallback. The overhead
  delta compares median batch times across processes and can be negative
  under noise. The fixture has no approved baseline or variance limits.
- Playback includes initialization, gameplay, checkpoint and offline
  mixing. A separate falling-body fixture measures physics steps and
  CPU extraction, submission and software completion. No CPU duration
  represents GPU time. All these spans use one calling thread. A zero
  duration stays in the raw samples and makes that timing unavailable.
  The fixed playback workloads allocate nonempty tick and audio buffers,
  so a zero allocation count cannot establish working instrumentation.
  Resident memory includes the growing result vector. RSS samples cannot prove
  absence of leaks or steady-state budget compliance.
- The renderer model explores four states and 20 offered edges with a
  dropped-loss negative control. The actual loss, reset, audio disconnect
  and shutdown checks use software resources. Physical device loss,
  native suspend/resume and cross-adapter portability remain open.
- The [startup](../../integration/platform_tests.blood),
  [installed scene](../../integration/export_scene_tests.blood) and
  [release](../../integration/export_release_tests.blood) tests run as
  fresh native cases. The collector merges their private traces in
  fixture order, independent of completion order. They retain independent
  release stages before deduplication, check the full manifest, file
  hashes and modes, and run installed games through update, failed update,
  rollback and uninstall. No field is ignored. Startup also fails on a
  malformed disposable database to check cleanup. Missing toolchain and
  incompatible module controls verify publication refusal.
- The game rejects a malformed Debug request. Binary marker and dynamic
  dependency checks are scoped to these game packages. Packaged backend
  Debug rejection, a supported OS/driver matrix, physical device absence
  and package-driven optional fallback negotiation all need separate
  evidence. No real user installation is touched.

## Linux release reproducibility

Use a fresh private output directory on Linux x86-64 with the pinned
Blood 0.0.26 installation and local socket access. Use binaries built
from the checkout under test. Keep the output private because it contains
local paths and the synthetic fixture's full CLI responses.

```sh
sh tools/build.sh release
python3 tools/platform/repro.py --out build/repro-evidence
python3 tools/platform/repro.py --check build/repro-evidence
python3 tests/platform/test_repro.py build/repro-evidence
```

The [collector](repro.py) accepts `--build DIRECTORY` for the headless
binaries. Run from a checkout of the exact procedure revision. Collection
compares the procedure files with Git HEAD before and after execution,
including new or missing integration modules. The executable identities
are recorded separately. It records the compiler and binary hashes before
running the [native release test](../../integration/export_release_tests.blood)
with the verdict cache disabled. The test also compares the private stages
when run directly without a collector.

For [QUAL-08](../../docs/architecture/delivery/qualification-design.md)
and [CONTENT-022](../../docs/architecture/delivery/content-design.md),
`a` and `repeat` issue separate release builds against one project lineage,
source digest, content pin and root set. Compare all five files before
publication can reuse a prior package. No manifest field, byte or mode is
ignored. The `reduced` export removes the paint root from that same build.
The texture, notice and capability must disappear. The third compilation
uses changed source and content for `b`. The installed game runs from
A, B and rolled-back A after the source moves offline.

Keep the registration, native verdict, command record, delivery log, four
stage directories and summary together. Recheck on the same procedure
revision with file modes intact and the registered Git commit available
locally. The checker validates its actual procedure blobs without fetching
objects or executing retained binaries. The [controls](../../tests/platform/test_repro.py)
alter private copies. Exit 0 covers this local fixture, 1 signals a
confirmed difference and 2 means missing, changed or incompatible evidence.
No target qualification, build provenance or publication approval follows.

## Linux headless regression

Use Blood 0.0.26, a fresh private evidence directory and a host that
allows signals to a direct child and reads of its `/proc/PID/smaps_rollup`.
Build from the checkout under test. Keep the binary with the run.

```sh
export BLOOD_NO_VERDICT_CACHE=1
mkdir -p build
blood test tools/platform/bench --engine native
blood build --release ichorbench.main -o build/ichor-bench
python3 tools/platform/steady.py --out build/steady-evidence
python3 tests/platform/test_steady.py build/steady-evidence
```

The [driver](steady.py) records the [local plan](steady.json), scripts,
environment and hashes before starting one disposable child per game.
Each cycle loads a checkpoint, queues a frame and audio, loses and rebuilds
the software adapters, resumes gameplay and unloads the resources.
At all five barriers the driver confirms the child's stop and continuation
with `waitid`. The benchmark checks stale handles, queued samples and
closed callbacks. It compares resumed ticks, final pixels and audio against
an uninterrupted playthrough.

PERF-04 uses current resident bytes after cycle resources leave scope.
The driver retains all rows outside the child. After two warmups, every
one of 16 unloads must stay within 2 MiB of the second unload's RSS.
This local allowance covers runtime and allocator variation. Bodies,
pending fences and pinned voices must return to zero on every unload,
including warmups. The bound cannot establish leak freedom.

The driver exits 0 for this regression passing, 1 for a contradiction
and 2 for missing evidence or unsupported access. Preserve the registration,
raw traces, stderr and summary for each attempt. The QUAL-07 observations
cover Linux process interruption at software boundaries. Physical device
loss, application suspension, OS sleep, other platforms and device budgets
remain open. The macOS collector and its qualification gates are unchanged.
