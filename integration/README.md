# Blood process checks

[Build](../docs/getting-started.md) · [Reproduce CI](../tools/ci/README.md) · [Evidence](../PROGRESS/evidence.md)

Run from the repository root as an ordinary user with Blood 0.0.26 and
the locked packages fetched. Build matching release and development tools
with `sh tools/build.sh dev`. Set `ICHOR_BIN_DIR` to the absolute binary
directory if you use another build. Use a disposable checkout for CI.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood test integration/ --list --json
blood test integration/ipc_tests.blood --engine native --timeout 600
blood test 'ichorchecks.launcher test_create_edit_reopen' --engine native --timeout 600
```

The [driver](driver_tests.blood) creates a private directory and runs real
processes. Its [guard](cleanup.sh) can clean up even when a failed assertion
bypasses deferred cleanup. [Storage](storage_tests.blood) also checks file
identity, private SQL state and two real kills. Keep [model exploration and
replay](../verification/README.md) separate. Test helpers and adapters stay
outside shipped binaries.

Give the integration run its own writable `BLOOD_PKG_CACHE` populated
from the lock. The storage fixture creates a disposable workspace and
runs `blood pkg lock --offline`. Check temporary space on the actual
fixture mount. [Documentation checks](docs_driver_tests.blood) copy
the reference library for each concurrent checkout. Record the failing
operation and errno separately from a test assertion.

## Selection

The [migration inventory](python-coverage.tsv) maps 38 Python sources
to 150 active cases. The historical comparison includes 39 additional
cases for the retired Projections tools. Prefix the last column with
`ichorchecks.` for an exact selector. Legacy paths identify the baseline.
Native-only controls need no legacy row.

CI verifies that every mapped case is discoverable and checks each selected
group against fresh native observations. **Smoke** and **full** are CI
groups. Other names in the group column are Blood tags. Select one tag at
a time. A bare `blood test integration/` would also request every manual
platform gate.

| Group | What runs |
| --- | --- |
| smoke | Raw debug rejection, delegation and launcher reopen |
| full | Smoke plus portable process cases, including crash recovery, delivery and recordings |
| tools, progress | Tool APIs and generated documentation in disposable copies |
| bench, timed | [Agent workflow](../tools/agent-bench/README.md) in full CI and [compiler delay](build_wait_tests.blood) or [real grant expiry](point_expiry_tests.blood), on demand |
| graphics | [CPU editor settings](graphics_tests.blood) across restart and [Dawn](cinema_editor_tests.blood) through memory Rune and authenticated IPC |
| rune, lldb, bundle, platform | [Host-specific pairs](../PROGRESS/native-parity.md) |

For standalone tooling and progress tests, build the native checkers outside
the product directory. The [CI entry point](../tools/ci/check.sh) sets these
paths automatically.

```sh
tools=$(mktemp -d)
sh tools/ci/build-tools.sh "$tools" ichorci progress ichorplatform
export ICHOR_CI_BIN="$tools/ichorci"
export ICHOR_PROGRESS_BIN="$tools/progress"
export ICHOR_PLATFORM_CHECK="$tools/ichorplatform"
```

The accounting and agent smoke cases test the existing Python benchmark.
Its [adapter](fixtures/observe.py) returns observations to Blood assertions.
Record the selected revision, tool versions and any
unavailable gate with the [verification evidence](../PROGRESS/evidence.md).

### Mesh at the source limit

The [two-client witness](mesh_limit_tests.blood) stages a split-top mesh,
checks the over-limit refusal and reopens the last fitting edit for Undo
and Redo. The timed case submits 20 new edits on independent copies of
the same closed project. Use matching tools. Measure the [CPU gesture](../editor/mesh_limit_tests.blood)
separately from RPC plan and CLI Apply.

```sh
blood test editor/mesh_limit_tests.blood --engine native --release --timeout 600 --show-output
blood test integration/mesh_limit_tests.blood --engine native --timeout 600 --show-output
```

Record host load, build mode, p95, maximum where available and any
provisional miss separately from the correctness result.

### Grant expiry across restart

Run this timed witness separately on an idle host with the same service and
CLI. It waits for the full one-hour grant, then kills and reopens the owner.
Leave the ordinary process lane and its timeout unchanged.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test integration/point_expiry_tests.blood --engine native --timeout 3700 --json
```

Require expired and then absent permissions to refuse fresh work. Exact
retry and digest-bound lookup must recover the original receipt, with one
edit event and an unchanged snapshot. Run the correction and explicit
revocation cases in [point_tests.blood](point_tests.blood) separately.

## Reopen an earlier paired publication

Use two independently built, trusted local Ichor toolsets on the same
platform with the pinned Blood compiler. Keep the producer unchanged.
Point `ICHOR_BIN_DIR` at the **reader** tools first. Record both binary
hashes and the producer’s
[importer identity](../engine/content/implementation.blood) from its
source revision. For the [upgrade case](paired_activation_tests.blood)
set both values explicitly.

```sh
ICHOR_TEST_PRODUCER_DIR="$previous_tools" \
ICHOR_TEST_PRODUCER_PIN="$previous_importer_digest" \
blood test integration/paired_activation_tests.blood -k "reopen a paired publication" --engine native --timeout 2100 --show-output
```

Only the first project service uses the earlier executable. Require the
old product key, catalog, first ground hit and two-tick state to survive
restart and installed play with the author tree offline. With both
variables absent this is a same-build control. A control alone cannot
qualify a version change. [Candidate checks](../engine/content/collision_tests.blood)
still require the current importer to publish.

## Reopen private authoring work

Use the [process setup](#selection) with both dev binaries. The
[child driver](host_driver_tests.blood) selects one uncached Rune memory
editor, rejects a pre-existing marker and requires a new
scenario-specific marker immediately before signal 9. On Linux a missing
or changed kernel OOM kill count invalidates the crash observation,
even if the kill was unrelated. Require the exact failed test and
signal, never a timeout, skipped test or generic nonzero exit.
Restart the project service with the fixture’s project and open
a new editor. Only the explicitly resumed tab may restore its private
input. Compare project and source facts independently through the CLI.

- [Scene and rail](mesh_reopen_tests.blood) isolates two drafts and
  checks a competing placement during Redo.
- [Seam](terrain_checkpoint_tests.blood) checks the private fork,
  game ground and a placement rebound by a peer.
- [Cel](sprite_checkpoint_tests.blood) checks the masked pixels.
  [Coat](texture_checkpoint_tests.blood) requires a new plan after Resume.
- [Dawn](cut_checkpoint_tests.blood) checks a shared cut at tick 192.
  [Music](music_checkpoint_tests.blood) retains layer input without saving it.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test integration/host_driver_tests.blood integration/texture_checkpoint_tests.blood integration/mesh_reopen_tests.blood integration/music_checkpoint_tests.blood integration/cut_checkpoint_tests.blood integration/sprite_checkpoint_tests.blood integration/terrain_checkpoint_tests.blood --engine native --timeout 2100 --json --show-output
```

Synthetic protected storage and disposable transfer files test the
hand-off across process loss. Run the [full kill and reopen checks](../docs/architecture/tooling/draft-recovery.md#kill-and-reopen)
with real credentials, revocation, a second principal and native windows
before qualifying recovery on a device.
