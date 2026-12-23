# Set up Blood on Linux x86-64 or macOS arm64

On 22 December 2026 we tested [Blood 0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19)
on Debian and macOS. Blood is pre-alpha. Ichor pins this version in
[`workspace.blood`](../../workspace.blood). The shipping target remains open.

Start in a fresh shell. Follow the section for your host, then use the
[shared install and starter commands](#install-and-check). See
[upstream's host requirements](https://github.com/anomalyco/blood/blob/v0.0.19/README.md#get-started)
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

**If native linking fails** with a thread-local storage (TLS) mismatch
in `libblood_std`, check `ld.lld --version` in the same shell. GNU ld 2.44
failed on this host. With LLD on `PATH`, the same project passed using
the stock standard library and default CPU settings.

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

We tested an Apple M1 on macOS 27.3.1 (26C91) with Xcode 27.3 (27C47),
macOS SDK 27.3, Apple Clang 21.0.0 (clang-2100.5.3.3) and Apple ld 27200.
The starter also passed with Command Line Tools 27.3.0.0.1796019205
selected for one shell via
`export DEVELOPER_DIR=/Library/Developer/CommandLineTools`.

We repeated the install with a fresh home and
`PATH=/usr/bin:/bin:/usr/sbin:/sbin`. The installer used `shasum` and the
starter used the bundled standard library and default CPU settings.
No LLD or Homebrew tools were needed.

## Install and check

The [installer](https://github.com/anomalyco/blood/blob/v0.0.19/tools/install/install.sh)
checks the release archive against `SHA256SUMS.txt` and sets the user's
default under `~/.blood`. Use a disposable home to leave another default
untouched (run `HOME=$(mktemp -d) && export HOME` in the fresh shell first).
The source checkout and sample stay in a temporary directory outside
Ichor. Skip the installer line if 0.0.19 is already the default in that home.

```sh
set -eu
work=$(mktemp -d)
git clone --depth 1 --branch v0.0.19 https://github.com/anomalyco/blood.git "$work/blood"
test "$(git -C "$work/blood" rev-parse HEAD)" = 2d107f137191b2c89b36998034017627a48fbf34
sh "$work/blood/tools/install/install.sh" --repo anomalyco/blood --version 0.0.19 --root "$HOME/.blood"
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
| `blood-0.0.19-linux-x86_64.tar.gz` | `1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8` |
| `blood-0.0.19-macos-arm64.tar.gz` | `7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128` |

### Verify the macOS binaries

On macOS, `blood --version` reported `blood 0.0.19 (#54f5e63e, store vintage #c0ae8ad1)`.
From the same directory, confirm both outputs are `Mach-O 64-bit executable arm64`.

```sh
file hello-dev hello-release
xcrun vtool -show-build hello-dev
xcrun vtool -show-build hello-release
```

Both builds recorded platform MACOS, minimum OS 15.0, SDK 27.3 and
linker LD 27200.0. The minimum OS is build metadata. We ran on 27.3.1.

## Ichor packages

Use the compiler-matched `.Blood` packages and the workspace lock.
The project database uses `bsqlite`. The editor and player use `ui`,
`ui.app` and `ui.desktop`. See the [storage and UI decision](../decisions-made/native-storage-and-ui.md).
No database credentials or separate editor toolkit checkout are needed.
Keep `verify` in test dependencies.

## Skill and evidence

Read the [Blood skill](https://github.com/anomalyco/blood/blob/v0.0.19/skills/blood/SKILL.md)
or `~/.blood/default/share/skill/SKILL.md`. Use `blood guide` offline.
The tagged skill's manual install example still names 0.0.18. Use the
0.0.19 installer command above for this check.

Run upstream's examples in the same shell. All 49 tests across 16
examples passed on each host.

```sh
bash "$work/blood/skills/blood/check-examples"
```

**[B-01 remains incomplete](blood-experiment-plan.md).** The starter and
upstream examples exercise the toolchain. An Ichor application, a GUI
and a native viewport each need separate evidence. Ichor still needs
a two-module fixture on its chosen target, diagnostics, debugger and
stale-symbol checks, rebuild and package comparisons, and a clean CI
repeat with [retained evidence](../../PROGRESS/evidence.md).
