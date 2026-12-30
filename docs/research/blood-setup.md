# Set up Blood on Linux x86-64 or macOS arm64

Ichor supports [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26)
only. The [workspace](../../workspace.blood), [lock](../../package.lock)
and [CI installer](../../tools/ci/install.sh) pin the same release.
The [qualification manifest](../../tools/qualification/manifest.json) records
the source revision and both archive hashes. Platform qualification is separate.

Start in a fresh shell. Follow the section for your host, then use the
[shared install and starter commands](#install-and-check). See
[upstream's host requirements](https://github.com/anomalyco/blood/blob/v0.0.26/README.md#get-started)
for CPU and OS support. Both hosts need Git, curl, tar and gzip.

## Linux x86-64

Use an x86-64-v3 CPU, glibc 2.27+, `sha256sum` and a C development environment.
An earlier setup used Debian 13 with glibc 2.41, an AMD EPYC 9V74 and
**Clang and LLD 19.1.7**.
Debian's `clang-19` and `lld-19` packages provide both commands under
`/usr/lib/llvm-19/bin`. If only the versioned names are available, run
`export PATH="/usr/lib/llvm-19/bin:$PATH"` first.

```sh
clang --version
ld.lld --version
```

Keep LLD on `PATH` for native linking. A TLS mismatch in `libblood_std`
with GNU ld was observed on an earlier toolchain. Ubuntu CI uses LLVM 18
for headless builds. The [desktop diagnostic](../../tools/ci/README.md#linux-desktop-blocker)
uses LLVM 19 and separately provisions Rune's native dependencies.

## macOS on Apple Silicon

Use macOS 15 or later with Xcode Command Line Tools. If needed, run
`xcode-select --install` and finish the installation first. Expect
`Darwin arm64` from `uname -sm`. If it reports `x86_64` on Apple Silicon,
reopen your terminal without Rosetta before installing Blood.

```sh
sw_vers
uname -sm
xcode-select -p
xcrun --show-sdk-version
xcrun clang --version
xcrun ld -v
```

The native Apple Silicon release reports
`blood 0.0.26 (#26b18274, store vintage #33f2e756)`. Check the archive
receipt below. Run [full CI checks](../../tools/ci/README.md#reproduce-locally)
separately from the starter. Interactive testing requires a display and Metal.

## Install and check

The [installer](https://github.com/anomalyco/blood/blob/v0.0.26/tools/install/install.sh)
checks the release archive against `SHA256SUMS.txt` and sets the user's
default under `~/.blood`. Use a disposable home to leave another default
untouched (run `HOME=$(mktemp -d) && export HOME` in the fresh shell first).
The source checkout and sample stay in a temporary directory outside
Ichor. Skip the installer line if 0.0.26 is already the default in that home.

```sh
set -eu
work=$(mktemp -d)
git clone --depth 1 --branch v0.0.26 https://github.com/anomalyco/blood.git "$work/blood"
test "$(git -C "$work/blood" rev-parse HEAD)" = 5e39bf1df33b6f948a10ad29dc8060682bf0233d
sh "$work/blood/tools/install/install.sh" --repo anomalyco/blood --version 0.0.26 --root "$HOME/.blood"
export PATH="$HOME/.blood/bin:$PATH"
blood --version
cd "$work"
blood new hello
cd hello
blood test --engine native
blood run
blood check
blood lint
blood build --dev -o hello-dev
blood build --release -o hello-release
./hello-dev
./hello-release
```

Expect one passing test, no lint findings and `hello from hello` from
each run. Add `$HOME/.blood/bin` to your normal shell's `PATH` to keep
using the install. The Linux release reports
`blood 0.0.26 (#9278c48e, store vintage #33f2e756)`. Those identifiers
are separate from the release tag's source commit above. Compare the output of
`cat "$HOME/.blood/default/.archive-sha256"` with the checksum for your host.

| Archive | SHA-256 |
| --- | --- |
| `blood-0.0.26-linux-x86_64.tar.gz` | `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6` |
| `blood-0.0.26-macos-arm64.tar.gz` | `d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028` |

### Verify the macOS binaries

Record the Mac compiler identity and confirm both outputs are
`Mach-O 64-bit executable arm64`.

```sh
file hello-dev hello-release
xcrun vtool -show-build hello-dev
xcrun vtool -show-build hello-release
```

Record the SDK, linker and minimum OS separately from the OS used to run the binaries.

## Ichor packages

Return to the Ichor root and run `blood pkg fetch`. Keep the compiler's
[cache](https://github.com/anomalyco/blood/blob/v0.0.26/docs/compiler-workflow.md#the-cache)
outside the checkout. Unix packages default to `~/.cache/blood/v1/pkgs`.
A private `BLOOD_PKG_CACHE` takes precedence over that location.
Keep the same package cache and source mirror when isolating a child process.
The project database uses `bsqlite`. The editor and player use `ui`,
`ui.app` and `ui.desktop`. See the [storage and UI decision](../decisions-made/native-storage-and-ui.md).
No database credentials or separate editor toolkit checkout are needed.
Keep `verify` in test dependencies.

Blood resolves nested Rune packages from the same release. Use the
[package guide](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/packages.md)
or `blood guide packages`. Populate a fresh cache with `blood pkg fetch`
before using `blood pkg fetch --frozen`. To recheck without network access
use `blood pkg fetch --offline` with the populated cache. CI also regenerates
the lock from manifests in isolation and compares bytes, including grants.
The [generated game SDK](../development.md#generated-code-and-dependencies)
keeps authored projects self-contained. Its source snapshots and trusted
manifest are independent of the workspace package cache.

## Upgrade an existing project

1. Before switching builds, [save any recordings](../examples/recordings.md)
   you want to keep. Close the old service and [back up the whole
   project](../getting-started.md#reopen-a-project), including `.ichor` and
   `.ichor-game`. Keep the matching old Ichor tools and compiler for replay.
   Work on a separate copy. Opening it can upgrade the database.
2. Install 0.0.26 as above and build the matching Ichor checkout with its
   checked-in lock. For authored Blood code coming from 0.0.23, review the
   release notes and API diffs for
   [0.0.24](https://github.com/anomalyco/blood/releases/tag/v0.0.24),
   [0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) and
   [0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26).
   See [upstream's upgrade guide](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/upgrading.md)
   for source rewrites. Review each change to authored files.
3. Create a fresh project with the same template to obtain a trusted
   `package.blood`. Use that exact manifest in the working copy.
   The [source reader](../../engine/gamecode/source.blood) checks generated
   files. Preserve authored sources and leave the stored snapshots untouched.
4. [Rebuild and play](../getting-started.md#build-and-play) the copy.
   Verify the new build and content identities and make a new recording.
   Old recordings remain tied to their original build. Never relabel a
   recording or binary to bypass a mismatch.

## Skill and evidence

Read the [Blood skill](https://github.com/anomalyco/blood/blob/v0.0.26/skills/blood/SKILL.md)
or `~/.blood/default/share/skill/SKILL.md`. Use `blood guide` offline.
Use the Ichor pin above for installation. For standalone evidence run
[the qualification fixtures](../../tools/ci/README.md#reproduce-locally).
[Workspace results](../../PROGRESS/work.md) cover the engine and CLI separately.
The [earlier setup record](https://github.com/ricky-yosh/Ichor/blob/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/research/blood-setup.md)
preserves the previous Mac environment and example counts.
