# Set up Blood on Linux x86-64 or macOS arm64

Ichor supports [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23)
only. The [workspace](../../workspace.blood), [lock](../../package.lock)
and [CI installer](../../tools/ci/install.sh) pin the same release.
The [qualification manifest](../../tools/qualification/manifest.json) records
the source revision and both archive hashes. Platform qualification is separate.

Start in a fresh shell. Follow the section for your host, then use the
[shared install and starter commands](#install-and-check). See
[upstream's host requirements](https://github.com/anomalyco/blood/blob/v0.0.23/README.md#get-started)
for CPU and OS support. Both hosts need Git, curl, tar and gzip.

## Linux x86-64

We tested Debian 13 with glibc 2.41 and an AMD EPYC 9V74. You need
`sha256sum` and a C development environment. We used **Clang and LLD 19.1.7**.
Debian's `clang-19` and `lld-19` packages provide both commands under
`/usr/lib/llvm-19/bin`. If only the versioned names are available, run
`export PATH="/usr/lib/llvm-19/bin:$PATH"` first.

```sh
clang --version
ld.lld --version
```

Keep LLD on `PATH` for native linking. A TLS mismatch in `libblood_std`
with GNU ld was observed on an earlier toolchain.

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

The Mac archive digest was checked from Linux. Repeat installation,
native execution and [the full CI checks](../../tools/ci/README.md#reproduce-locally)
on an Apple Silicon Mac before claiming results for this pin.

## Install and check

The [installer](https://github.com/anomalyco/blood/blob/v0.0.23/tools/install/install.sh)
checks the release archive against `SHA256SUMS.txt` and sets the user's
default under `~/.blood`. Use a disposable home to leave another default
untouched (run `HOME=$(mktemp -d) && export HOME` in the fresh shell first).
The source checkout and sample stay in a temporary directory outside
Ichor. Skip the installer line if 0.0.23 is already the default in that home.

```sh
set -eu
work=$(mktemp -d)
git clone --depth 1 --branch v0.0.23 https://github.com/anomalyco/blood.git "$work/blood"
test "$(git -C "$work/blood" rev-parse HEAD)" = f3fc22cb0beab5bef698feaf274a7d472deb61af
sh "$work/blood/tools/install/install.sh" --repo anomalyco/blood --version 0.0.23 --root "$HOME/.blood"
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
using the install. Compare the output of
`cat "$HOME/.blood/default/.archive-sha256"` with the checksum for your host.

| Archive | SHA-256 |
| --- | --- |
| `blood-0.0.23-linux-x86_64.tar.gz` | `22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a` |
| `blood-0.0.23-macos-arm64.tar.gz` | `f211878a859e2c230a952092a10b07979783afc18d68ab321f4ea927c3e34355` |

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
[cache](https://github.com/anomalyco/blood/blob/v0.0.23/docs/compiler-workflow.md#the-cache)
outside the checkout. Unix packages default to `~/.cache/blood/v1/pkgs`.
A private `BLOOD_PKG_CACHE` takes precedence over that location.
Keep the same package cache and source mirror when isolating a child process.
The project database uses `bsqlite`. The editor and player use `ui`,
`ui.app` and `ui.desktop`. See the [storage and UI decision](../decisions-made/native-storage-and-ui.md).
No database credentials or separate editor toolkit checkout are needed.
Keep `verify` in test dependencies.

## Skill and evidence

Read the [Blood skill](https://github.com/anomalyco/blood/blob/v0.0.23/skills/blood/SKILL.md)
or `~/.blood/default/share/skill/SKILL.md`. Use `blood guide` offline.
Use the Ichor pin above for installation. For standalone evidence run
[the qualification fixtures](../../PROGRESS/blood-runs.md#reproduce).
[Workspace results](../../PROGRESS/work.md) cover the engine and CLI separately.
The [earlier setup record](https://github.com/ricky-yosh/Ichor/blob/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/research/blood-setup.md)
preserves the previous Mac environment and example counts.
