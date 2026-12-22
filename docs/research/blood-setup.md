# Set up Blood on Linux x86-64

On 22 December 2026 we tested [Blood 0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19)
on Debian 13 with glibc 2.41 and an AMD EPYC 9V74. Blood is pre-alpha.
The version below reproduces this check. Ichor has no compiler pin or
selected shipping target.

Use [upstream's host requirements](https://github.com/anomalyco/blood/blob/v0.0.19/README.md#get-started)
for CPU and OS support. The steps use Git, curl, tar, gzip, sha256sum
and a C development environment. We used **Clang and LLD 19.1.7**.
Debian's `clang-19` and `lld-19` packages provide both commands under
`/usr/lib/llvm-19/bin`. If only the versioned names are available, run
`export PATH="/usr/lib/llvm-19/bin:$PATH"` first.

## Install and check

Run in a fresh shell. The [installer](https://github.com/anomalyco/blood/blob/v0.0.19/tools/install/install.sh)
checks the release archive against `SHA256SUMS.txt` and sets the user's
default under `~/.blood`. Use a disposable home to leave another default
untouched. The source checkout and sample stay in a temporary directory
outside Ichor. Skip the installer line if 0.0.19 is already your default.

```sh
set -eu
clang --version
ld.lld --version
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
using the install. The tested Linux archive's SHA-256 was
`1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8`.

**If native linking fails** with a thread-local storage (TLS) mismatch
in `libblood_std`, check `ld.lld --version` in the same shell. GNU ld 2.44
failed on this host. With LLD on `PATH`, the same project passed using
the stock standard library and default CPU settings.

## Skill and evidence

Read the [Blood skill](https://github.com/anomalyco/blood/blob/v0.0.19/skills/blood/SKILL.md)
or `~/.blood/default/share/skill/SKILL.md`. Use `blood guide` offline.
To repeat upstream's examples in the same shell, run
`bash "$work/blood/skills/blood/check-examples"`. All 49 tests across
16 examples passed here.

**[B-01 remains incomplete](blood-experiment-plan.md).** The starter and
upstream examples exercise the toolchain. Ichor still needs a two-module
fixture on its chosen target, diagnostics, debugger and stale-symbol checks,
rebuild and package comparisons, and a clean CI repeat with
[retained evidence](../../PROGRESS/evidence.md).
