# Blood development probes

These are development fixtures for [B-01 through B-08](../docs/research/blood-experiment-plan.md).
They run independently of the engine. A passing fixture applies only to its
declared mechanism. No platform, milestone or engine contract is promoted here.

## Reproduce

Follow [Blood setup](../docs/research/blood-setup.md). Return from
`$work/hello` to the [Ichor workspace root](../docs/getting-started.md#build)
in the same shell. Keep `$work` and its v0.0.26 source checkout.
Use Python 3, Git, Clang and the host linker.
On Linux include LLD and binutils on PATH. On macOS select Xcode or its
command-line tools. Run as a regular user so file permissions apply.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood pkg fetch
BLOOD_NO_VERDICT_CACHE=1 blood test integration/qualification_tests.blood --engine native
sh tools/ci/build-tools.sh "$work/tools" probes
"$work/tools/probes" --out "$work/evidence" --blood-src "$work/blood"
```

Use a fresh output directory for each run. The runner snapshots its
[plan](../tools/qualification/manifest.json) and inputs, checks the compiler
version, installer checksum marker and upstream revision, then copies the
tracked, clean `pkg/verify` sources into a test-only workspace. It uses isolated homes and compiler
stores, disables verdict caching, and rejects unexpected selections, skips,
refusals, cached results and replay drift. The release installer verifies
the archive. The runner requires its checksum marker next to the resolved
executable, compares it to the target pin and separately hashes the binary.
A failed setup skips B-01. A failed or skipped B-01 skips B-02 through B-08.

Archive the entire output tree even on failure. `summary.json` lists
file digests. Each probe record identifies its range of numbered logs with
commands, environment, stdin, stdout, stderr and exit status. Timed-out
commands retain partial output and the timeout with no exit status. Keep these
local paths and machine details in authorized storage. The runner exits
nonzero on fixture failures. A successful exit cannot establish evidence
retention, independent CI execution or target qualification.

## Blood 0.0.26 on Linux

On 29 December 2026, the command above passed setup and B-01 through B-08
on Debian 13 x86-64 with Clang, LLD and LLDB 19.1.7. See the
[migration record](work.md#blood-0026-on-linux) for build and test scope.
The probe used `ea91aec8` plus the Linux debugger change `nxumttyt`,
[the pinned inputs](../tools/qualification/manifest.json) and a clean copy
of the matching test-only verification package.

- In B-01 the planted grid failure at seed 0 shrank from 535 to 1 in
  14 probes. The VM reproduced both witnesses. Native taped replay
  refused the original as required by the [runner check](../tools/qualification/runner/).
- LLDB originally failed to launch under the host's personality restriction.
  Keeping ASLR enabled let the original and rebuilt binaries stop on line 6
  and exit successfully. Neither dev run exposed `rows` in `frame variable`.
  Both optimized runs were `bound-only`. Local inspection remains open.
- The private summary digest starts `eb681232b5cd79af`. Retention is
  unverified and qualification incomplete. No hosted or Mac result follows.

## Blood 0.0.23 on Linux

At `dd64d8c` on Debian 13 x86-64, setup and B-01 through B-08 passed
using the [then-current pins](https://github.com/ricky-yosh/Ichor/blob/dd64d8c3c71117c5ba899ba40e4e3e0e04ed5d11/tools/qualification/manifest.json),
Clang and LLD 19.1.7. The installed compiler reported `#304e45c1`,
store `#ce5d0f30`. Its executable SHA-256 was
`94a976eface5c6d2aa6e47ecc67791e0efbd041c6cc01b56c430428855e3d654`.

- B-01 reproduced the seeded VM failure and replayed both the original and
  reduced inputs before and after correction. All four symbol probes
  reported `missing-lldb`. Debugger operation remains open.
- [B-04](../tools/qualification/checks/schedule_tests.blood) compared both
  modeled publication orders with overlapping workers on distinct threads.
  The planted fault exposed `[5, 3, 13]` on trace `[1, 0, 2]`. The fixed
  reduction produced 11 in either order. Cancellation and drain also passed.
- The [virtual clock probe](../tools/qualification/host/clock_tests.blood)
  encountered a lint false positive. The [sleep rule](https://github.com/anomalyco/blood/blob/v0.0.23/compiler/lint/rules/test_quality.blood#L1824-L1836)
  misses [SimClock](https://github.com/anomalyco/blood/blob/v0.0.23/std/tasks.blood#L1926-L1931).
  Calling its underlying fiber sleep kept the exact one-second VM
  assertion and passed lint without suppressions.
- The local summary records `retention_verified: false` and
  `target_qualification: incomplete`. Repeat independently on Ubuntu and
  macOS arm64. See the separate [Ichor run](work.md#blood-0023-migration).

## Local observations

These Mac results predate the current pin. They provide no 0.0.23 qualification.

On 22 December 2026 the local development host ran macOS 27.3.1 on arm64
with Apple Clang 21.0.0 (clang-2100.3.34.2) and Apple ld 27037.1.
The installed Blood release reported 0.0.19 (#54f5e63e, store #c0ae8ad1).
The source checkout for verify was 2d107f137191b2c89b36998034017627a48fbf34.
The startup log records the selected SDK path. The executable's build
metadata separately names SDK 27.3 and minimum macOS 15.0.

The first local attempt stopped because the sandbox denied processor
model discovery. A separate read reported Apple M4 Max. A second attempt
selected a VM-only property in a native batch and the runner refused it.
The revised harness reports missing processor metadata. It snapshots
inputs before compilation and selects explicit test engines. The next
full run completed all eight local fixture lanes. The fourth run added
negative controls for ownership and publication order, a rendezvous
between publishers and an explicit save migration.

The boot fixture has two modules. The application accepts a bounded row
count and calls its grid dependency. A bad width produced `type_mismatch`
at `boot/grid.blood:4:22`. The bad rounding control failed at 535 rows,
reduced to 1 and reproduced both failures on the VM. After restoring the
implementation both replays and seeds 0 through 99 passed. The boundary
case ran natively. The tape test's native refusal is an expected control.

```sh
blood test --replay 'bt1_13_boot.grid.fit_0_535' --engine vm
blood test --replay 'bt1_13_boot.grid.fit_0_1' --engine vm
```

The runner executes these commands inside the generated boot workspace,
first with the retained `bad-rounding.blood` in place of `boot/grid.blood`,
then with the original dependency. Keep the test and package names unchanged.

| Probe | Observation and scope |
| --- | --- |
| B-01 | Both clean packages ran with only `boot` present. Input 26 produced 50 cells. Changing the width from 25 to 16 produced 32 cells and a different binary. The runner compared relative path, executable mode and raw SHA-256. |
| B-02 | A two-field C-layout position measured 16 bytes with alignment 8. A copied value stayed unchanged across mutation. A stale generation failed after slot reuse. The compiler rejected a read after move. Two normal releases and a partial-initialization unwind each released once. |
| B-03 | Static and dynamic C linkage exercised a borrowed record, caller-owned mutable slices, a synchronous callback on the caller thread, partial allocation failure, teardown and use after close. A first by-value declaration failed with exit 4. The working C parameter is `const Pair *`. |
| B-04 | DFS covers two publishers followed by one exclusive writer. Two overlapping native threads published both orders. Assigning values by arrival gave 13 instead of 11 on [1, 0, 2]. The reduced schedule retained all three steps. The bounded queue dropped the newest sample on overflow, cancelled the producer, rejected a send after close and drained accepted samples. No real-time guarantee. |
| B-05 | A typed catalog and a local descriptor survived export, import and migration. The scene preserved unknown optional extension data. Invalid bindings and malformed or unknown operations left state unchanged. The VM generated 100 field-name and operation mutations. |
| B-06 | An embedded game module denied an external origin and a missing service. After restart the migration renamed score to points and preserved 41. An incompatible candidate unwound its lock and preserved the last usable state. No dynamic unload or trust infrastructure was tested. |
| B-07 | A single JSON-RPC call per process used standard streams and local files. Closing the reader before a store lost the response. A fresh process observed the saved value. The old open descriptor retained its contents across replacement. A denied read left the replacement intact. The VM advanced the virtual clock by one second. |
| B-08 | Fresh dev and release processes ran two integer streams with forward and reverse publication and spans on and off. Every tick was checked against independent modular arithmetic. Measurements include thread allocation counters, process CPU time and monotonic elapsed time. One paired sample per configuration establishes no performance budget. |

### Run fingerprints

After review, three runner regressions passed. The fifth run then passed
all eight local fixtures. All 195 recorded files matched the summary.
This was a pre-commit run on base 286e785c7c37e25343990422d019042bf55541ff
with the staged fixture inputs. Keep the output directory with its
114 command logs. These digests alone cannot recover it.

| Item | SHA-256 |
| --- | --- |
| Fixture plan | d97bab2dad6a484876df24efd54cc6c86efcfee3df91bae8f04d1b432e213849 |
| Local summary | 4dbb973797cedde0836a6306be23de92f5ce7ec2de08532909498aaf0f02a605 |
| First and clean packages | 8c8a7abfbba8696a2f4fe0ba1ac29e9c3868ffdfade56f37d5c3621766f3253d |
| Edited package | 58898683c0e3311fddcf95a5e28f34d0066c13ab309eecdd79228e0d83d0c0ce |

### Gaps

LLDB bound `grid.blood:6` in both symbol builds, including the inlined
release function. macOS denied process attachment. Stack and locals remain
unobserved. The runner checks the executable, symbols and source digests
before debugger launch and rejects mismatched binaries or edited source.
That guard belongs to this harness.

For subsequent automation see [continuous builds](work.md#continuous-builds).
This local run leaves durable artifact retrieval, other devices and any
shipping target open. No window, display, GPU, audio device or
network was used. The ordinary headless process check does not prove
physical device absence or the engine's CLI and backend behavior.
