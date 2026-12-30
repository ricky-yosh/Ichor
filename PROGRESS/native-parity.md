# Python to Blood parity

For current testing, start with the [host pairs still required](#pairs-still-required)
and [Blood selectors](../integration/README.md#selection). The migration
counts below include the retired Projections cases. See [continuous builds](work.md#continuous-builds)
for later runs and [CI](../tools/ci/README.md) for today's selection.

## Local comparison

The [paired run](../integration/compare.md) used `fea80a5` on Linux x86-64
with Blood 0.0.19 and Clang/LLD 19.1.7. Both suites used the same five
tools built at `44ec930`. Their SHA-256 hashes matched before and after
both runs. The [inventory](../integration/python-coverage.tsv) uses paths
from `fea80a5`. In `2a7dff4` the Python platform fixture was corrected for
vertical movement, scene builds and a missing compiler before comparison.

| Observation | Result on this host |
| --- | --- |
| 172 distinct Python methods | 159 passed, one LLDB skip, 12 require Darwin evidence. The platform collector repeated two delivery methods. |
| Six Python scripts | Storage, benchmark, offline browser and editor graphics passed. Installed player, other editor scenarios and speech package remain open. |
| Blood counterparts | 167 fresh native cases plus the CPU editor case passed. These cover 163 mapped cases and five additional controls at this revision. No cached results, skips, omissions or refusals. |
| Delivery follow-up at `e5c8233` | All 172 legacy event signatures present, five extra observations. Recovered before and after an independent rebuild. Both stage pairs matched on bytes and modes. The verifier rejected 25 trace mutations on each side. |

One earlier `test_scene_games` run at `f3672cd` exited 5. The full rerun,
the paired run and ten fresh repetitions at `c223e7c` passed. The cause
remains unknown. Since `35565cd`, failures identify the launcher operation
without printing its arguments or grant.

The cutover removed 39 redundant Python files. Five host scripts remained
and the windowless editor case moved to Blood. The [tool adapters](../integration/README.md#selection)
still need Python for the software they exercise. No engine target depends
on the test package.

## After the migration

On Debian 13 x86-64, **170 of 196** distinct native driver cases passed
across the runs below. Matching by name removes overlap between runs.
That covers 163 mapped cases plus seven native controls. The remaining
26 lacked matching host evidence at that revision. These local results leave release gates open.

| Revision | Fresh observations |
| --- | --- |
| `6c5c4f7` | Separate clean [CI checkouts](../tools/ci/README.md) passed smoke (17 focused, 37 tooling, 3 process) and the full selection (541 headless, 37 tooling, 91 process). Five rebuilt binaries matched the paired hashes. The separate LLDB session skipped. |
| `f1d30d1` | All 91 portable process cases and the delayed compiler case passed with failing `python` and `python3` probes first on `PATH`. Both probes fired on demand and neither ran during testing. Separately, 84 editor and player memory tests and the CPU graphics restart case passed. |
| `c223e7c` | 64 progress, offline Projections, renderer, browser and agent checks passed, including 24 progress checks also in CI. |

The full run also passed seven [edit pilot](audit-fixes.md#edit-pilot-at-44ec930)
tests and both fresh replays. The five-action and two-action histories
passed on the clean server and caught the partial commit on the mutant.
The tokens, actions, fault witness, expected and observed values matched
the earlier run at `44ec930`.

## Pairs still required

At `c223e7c` all 26 strict native cases failed on this Linux host.
The Python attempts reached the same missing prerequisites. Both sides
used the same binaries. Window cases reached the unavailable host,
strict debugging returned `debug.unavailable`, and the bundle and report
checks lacked their macOS inputs. No substitute data was supplied.

Keep these Python controls until both versions pass on matching inputs.
Retain the [evidence](evidence.md) from each pair.
Use `export ICHOR_BIN_DIR="$PWD/build"` and `export BLOOD_NO_VERDICT_CACHE=1`.
Run each group separately with
`blood test integration/ --tag GROUP --engine native --timeout 2100 --show-output`.
Discovery, a missing-input failure and a host skip give no positive result.

| Group | Run both on the same revision | Unverified here |
| --- | --- | --- |
| lldb | `ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 tests/source_debug/check.py -v` and the [live case](../integration/source_debug_tests.blood) | No `/usr/bin/lldb` on this Linux host. Check the breakpoint, paused frame, step and exit on a permitted host. Portable controls still run in full CI. |
| rune | [Editor scenarios](../editor/README.md#verification) including all five project templates and [installed player](../tests/player/smoke.py) with both starter and shooter | Twelve window cases. Match scene, job and installed state. Retain screenshots separately. Physical display QA remains open. |
| bundle | `sh tools/build.sh desktop` then [speech package check](../tests/speech/package.py) and [bundle case](../integration/speech_tests.blood) | Requires macOS, real apps, `otool` and `plutil`. The portable section parser cannot check a deployed app. |
| platform | [Collect](../tools/platform/README.md) on Darwin arm64 and run the [Python](../tests/platform/test_check.py) and [Blood](../integration/platform_report_tests.blood) cases on copies of the same evidence | Fourteen report controls require the same retained observations via `ICHOR_PLATFORM_EVIDENCE`. Set `ICHOR_PLATFORM_CHECK` to the absolute path of the Blood checker. The installer history control runs with tools. |

## Linux reproduction

The [hosted 0.0.26 run](https://github.com/ricky-yosh/Ichor/actions/runs/52661181611)
linked both Rune apps against wgpu-native and ran their help commands.
The following failure describes Blood 0.0.19 only.

The original run used a fresh native object cache and Clang 19 on Linux
x86-64 with Wayland client, XCB and xkbcommon headers visible to Clang.
See the [current desktop gate](../tools/ci/README.md#linux-desktop-blocker)
before repeating the editor build.

```sh
mkdir -p build
blood build --release ichoreditor.main -o build/ichor-editor
```

The external [UI header](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/ui/linux/ui_linux.h#L73-L75)
emits GNU inline assembly for ELF dependencies. The
[compiler](https://github.com/anomalyco/blood/blob/v0.0.19/compiler/emit/native/compile.blood#L13-L26)
adds `-fno-gnu-inline-asm` for external packages, so `shell_linux.c`
reports `GNU-style inline assembly is disabled`. Keep that protection.
Without the desktop headers the fail-closed host stub builds. Running
`python3 editor/smoke.py build/ichord build/ichor` and the corresponding
native case then reports an unavailable window host. The [CPU graphics
case](../integration/graphics_tests.blood) passed separately with the
[headless headers](../integration/compare.md#debian-13-headless-graphics).
