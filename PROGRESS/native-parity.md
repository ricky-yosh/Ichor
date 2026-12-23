# Python to Blood parity

[Drivers and selectors](../integration/README.md) · [CI](../tools/ci/README.md) · [Evidence rules](evidence.md)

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

One earlier `test_scene_games` run at `f3672cd` exited 5. Isolated retries,
the full rerun and the paired run passed. Cause unknown. `35565cd` now
reports the failing launcher operation without its arguments or grant.

The cutover removed 39 redundant Python files. Five host scripts remain,
with the windowless editor case moved to Blood. The [tool adapters](../integration/README.md#selection)
still need Python for the software they exercise. No engine target depends
on the test package.

## Pairs still required

Keep these Python controls until both versions pass on matching inputs.
Use `export ICHOR_BIN_DIR="$PWD/build"` and `export BLOOD_NO_VERDICT_CACHE=1`.
Run each group separately with
`blood test integration/ --tag GROUP --engine native --timeout 2100 --show-output`.
Discovery, a missing-input failure and a host skip give no positive result.

| Group | Run both on the same revision | Unverified here |
| --- | --- | --- |
| lldb | `ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 tests/source_debug/check.py -v` and the [live case](../integration/source_debug_tests.blood) | No `/usr/bin/lldb` on this Linux host. Check the breakpoint, paused frame, step and exit on a permitted host. Portable controls still run in full CI. |
| rune | [Editor scenarios](../editor/README.md#verification) including all five project templates and [installed player](../tests/player/smoke.py) with both starter and shooter | Twelve window cases. Match scene, job and installed state. Retain screenshots separately. Physical display QA remains open. |
| bundle | `sh tools/build.sh desktop` then [speech package check](../tests/speech/package.py) and [bundle case](../integration/speech_tests.blood) | Requires macOS, real apps, `otool` and `plutil`. The portable section parser cannot check a deployed app. |
| platform | [Collect](../tools/platform/README.md) on Darwin arm64 and run the [Python](../tests/platform/test_check.py) and [Blood](../integration/platform_report_tests.blood) cases on copies of the same evidence | Twelve negative controls require genuine `build/platform-evidence` or the same path supplied to Python and via `ICHOR_PLATFORM_EVIDENCE`. |

## Linux reproduction

With the pinned **Blood 0.0.19** and a fresh native object cache, use
Clang 19 on Linux x86-64 with Wayland client, XCB and xkbcommon headers
visible to Clang. From the fetched Ichor workspace run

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
