# Reproduce the migration comparison

Historical procedure for `fea80a5`. Only the archived tree below contains
both suites and the retired viewer. Use [current native selectors](README.md#selection)
and [remaining host checks](../PROGRESS/native-parity.md#pairs-still-required)
for development. [Comparison results](../PROGRESS/native-parity.md) · [Case map](python-coverage.tsv)

Use a private Linux x86-64 checkout, [Blood 0.0.19](../docs/research/blood-setup.md)
and the offline viewer prerequisites in `PROGRESS/projections-native-checks.md` at `fea80a5`.
Set `ICHOR_NATIVE_BIN` and `CHROMIUM` before starting. Use a Clang setup
that can build the [headless UI](../PROGRESS/native-parity.md#linux-reproduction).
The traces contain local paths and raw fixture observations. Keep them private.

## Match the inputs

The comparison uses a disposable copy at `fea80a5`, where both suites exist.
From the current repository root run

```sh
set -eu
umask 077
out=$(mktemp -d)
mkdir "$out/tree" "$out/native"
git archive fea80a5 | tar -xf - -C "$out/tree"
cd "$out/tree"
export BLOOD_NO_VERDICT_CACHE=1 ICHOR_BIN_DIR="$PWD/build"
export XDG_CONFIG_HOME="$out/config"
mkdir "$XDG_CONFIG_HOME"
blood pkg fetch
sh tools/build.sh dev
sha256sum build/* > "$out/build.sha256"
```

### Debian 13 headless graphics

On the test host, Clang 19 used a private copy of its resource headers
with links resolved and the system architecture headers alongside them.
The following setup passed the CPU graphics case from empty caches.
Use it only with that toolchain layout. It does not enable Rune windows.

```sh
ccroot="$out/llvm"
mkdir -p "$ccroot/bin" "$ccroot/lib/clang/19"
cc=$(readlink -f "$(command -v clang)")
cp "$cc" "$ccroot/bin/clang"
ln -s "$(dirname "$cc")/../lib/libclang-cpp.so.19.1" "$ccroot/lib/"
cp -RL "$(clang -print-resource-dir)/include" "$ccroot/lib/clang/19/"
cp -RL /usr/include/x86_64-linux-gnu/asm "$ccroot/lib/clang/19/include/"
export BLOOD_CC="$ccroot/bin/clang"
```

## Run each side

```sh
python3 -B -m unittest discover -s PROGRESS/tools -p 'test_*.py' -v
python3 -B PROGRESS/tools/smoke_viewer.py
python3 -B tools/ci/test_ci.py -v
python3 -B tools/qualification/test_run.py -v
python3 -B tests/agent-bench/accounting.py -v
python3 -B tests/agent-bench/smoke.py
python3 -B editor/smoke.py build/ichord build/ichor --graphics
for file in tests/*/check.py tests/launcher/import_assets.py tests/launcher/workflow.py \
    tests/playback/recordings.py tests/playback/templates.py tests/point/authored.py tests/preview/game.py
do
    python3 -B "$file" -v
done
python3 -B storage/tests/restart.py
python3 -B tests/platform/package.py "$ICHOR_BIN_DIR" "$out/python"
python3 -B tests/launcher/build_wait.py -v
sha256sum --check "$out/build.sha256"
```

```sh
set -- integration/ --skip-tag lldb --skip-tag rune --skip-tag platform --skip-tag bundle --skip-tag graphics
blood test "$@" --list --json > "$out/selected.json"
ICHOR_DELIVERY_OUT="$out/native" blood test "$@" --engine native --timeout 600 --json > "$out/observed.json"
blood test integration/graphics_tests.blood --engine native --timeout 2100 --show-output
sha256sum --check "$out/build.sha256"
```

Compare the selected names, case counts, completed native observations
and the Python method names against the map. Require zero cached, skipped,
omitted or refused native cases. Keep a Python debugger skip separate.
For delivery compare `delivery.jsonl` in `$out/python` to the native lanes
in scene, missing, release order. Check receipt types, failures, installed
ticks and package hashes. Compare the two independent stages **within**
each run. Separate projects have different lineages.
