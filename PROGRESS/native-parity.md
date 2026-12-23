# Python to Blood parity

[Drivers and selectors](../integration/README.md) · [CI](../tools/ci/README.md) · [Evidence rules](evidence.md)

Use `fea80a5` for a side-by-side run. It contains both suites, including
the [corrected platform baseline](../integration/platform_tests.blood)
from `2a7dff4`. Compare the [inventory](../integration/python-coverage.tsv)
with discovery and fresh execution separately. The filename in column one
is relative to that revision. Keep the build hashes fixed. Run as a regular
user with the [locked toolchain](../docs/research/blood-setup.md),
`export ICHOR_BIN_DIR="$PWD/build"` and `export BLOOD_NO_VERDICT_CACHE=1`.
Do not compare counts alone. In particular,
the platform script reruns two inherited delivery cases with trace
collection, and each UI script covers multiple scenarios.

## Pairs still required

Keep these Python controls until both versions pass on matching inputs.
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
case](../integration/graphics_tests.blood) exercises a separate path.
