# Reproduce Blood CI

Use a fresh Ichor checkout with no `build/` directory. Install Python 3,
Git, curl, tar and the [native prerequisites](../../docs/research/blood-setup.md).
The [workflow](../../.github/workflows/blood.yml) selects
[Ubuntu x86-64 and macOS arm64](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
The installer refuses other hosts.

```sh
set -eu
work=$(mktemp -d)
sh tools/ci/install.sh "$work/blood"
export PATH="$work/blood/compiler/bin:$PATH"
export BLOOD_PKG_OFFICIAL_REPO="$work/blood/source"
export BLOOD_PKG_CACHE="$work/blood/pkgs"
git ls-files --error-unmatch package.lock
git diff --exit-code HEAD -- package.lock
python3 -B PROGRESS/tools/implementation.py
python3 -B PROGRESS/tools/render.py --check
python3 -B PROGRESS/tools/queue.py --check
python3 tools/ci/check.py --out "$work/workspace"
git diff --exit-code HEAD -- package.lock
```

For local inputs use `sh tools/ci/install.sh NEW_DIR BLOOD_GIT_DIR ARCHIVE`.
Both modes check the tagged commit before running the upstream installer.
It checks the host-specific SHA-256 and archive members before extraction.
The private install leaves the developer's default compiler alone.

## Default checks

The progress checks validate implementation references, generated files
and [creator workflow](../../PROGRESS/creator-workflows.md) stage ownership.
After fetching the lock, both modes run [Blood tooling and progress
checks](../../integration/README.md) against the real tool entry points.
The Python runner records commands, discoveries and native verdicts.
Compare `driver-inventory.json` with `tooling.json` and either `smoke.json`
or `process.json`. Only the execution files show what actually ran.

Pushes and pull requests run focused native checks of scene transactions,
wire format, player privacy, bsqlite storage integrity and development
catalog visibility. CLI smoke tests use development builds of the ordinary
server and client to check delegation boundaries and rejection of raw
debug requests without changing the scene. The launcher
check creates, edits, closes and reopens a temporary project. It verifies
session identity and compares discovery with actual playback. The benchmark
collector and device tests are excluded from hosted CI.

The workspace check resolves the package manifests against the local pinned
source in a new directory. It compares the full lock byte for byte, checks
source revisions, content hashes and the test-only verification dependency,
then fetches offline. Both hosts check and lint all workspace members.
The SDK check compares the editable game's generated declarations with
`engine/gamecode/contract.blood`. If you change that contract, regenerate
with `python3 tests/gamecode/sync_sdk.py --write` and review compatibility
with existing source snapshots and releases.

The private trial runs the game's template systems inside the host.
After editing those templates or the SDK helpers, regenerate their pure
implementations with `python3 tests/gamecode/sync_templates.py --write`.
CI compares both sets of generated sources byte for byte.

The opt-in full checks also run source import, editable game journeys,
private recordings and Point & Tell on verified events. These exercise
the actual compiler, executable, CLI and service. Offscreen Rune scenarios
run separately from physical device QA.

## Manual qualification

Only manual workflow dispatch with the **full** input selected enables the
long suite. For the equivalent local run, use a fresh checkout, follow the
setup above and replace the default check command with these two commands.

```sh
python3 tools/qualification/run.py --out "$work/probes" --blood-src "$BLOOD_PKG_OFFICIAL_REPO"
python3 tools/ci/check.py --full --out "$work/workspace"
```

* The [compiler probes](../qualification/) record B-01 through B-08 separately.
* Both hosts run the native headless tests. macOS also runs the memory UI
  tests and builds the release editor. The [Metal smoke test](../../editor/README.md)
  requires separate access to a device. Discovery and execution must match,
  with zero failures, skips, cached verdicts, refusals or omissions.
* The runner builds release and development tools, records release hashes
  and checks for development markers with positive controls in the debug tools.
  [Process tests](../../integration/README.md#selection) exercise real
  sessions, compiler jobs, independent storage observations, delivery
  hashes, installed launch and rollback. The separate Python debugger
  control remains until a live session passes in both drivers. Its skip
  appears in `source-debug.log`. Success also requires the native live case.
  Set `ICHOR_REQUIRE_SOURCE_DEBUG=1` to make host unavailability fatal.
* The [scene pilot](../../verification/) builds the real service and a
  mutated service separately. The gate checks native verdicts for the
  ordinary cases and both replay witnesses. Keep the evidence, binaries and
  test records together. Replay scripts name the original absolute paths.

The workflow bundles the available output even on failure.
[Tar preserves executable modes](https://github.com/actions/upload-artifact#permission-loss)
and includes hidden replay traces. Full runs include development binaries and
mutants for diagnosis. Never distribute this bundle as a product.
