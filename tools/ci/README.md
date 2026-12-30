# Ichor builds and releases

## Download a verified build

1. Open [Ichor Blood](https://github.com/ricky-yosh/Ichor/actions/workflows/blood.yml).
   Choose a successful **main** push or a trusted manual **full** or **package** run.
   Confirm the commit SHA. PR checks do not produce applications.
2. Sign in and download **verified-Ichor-…** for your machine under **Artifacts**.
   Extract GitHub's outer ZIP into an empty folder. Keep the inner archives intact.
   Alternatively, use `gh run download RUN_ID -R ricky-yosh/Ichor -p 'verified-Ichor-*' -D builds`
   and enter the folder for one target. Development downloads expire after 14 days.
3. Read the JSON manifest. Check `commit`, `suite`, `target`, `signing`, `status: verified`
   and the smoke results, including any window checks marked `not run`.
   Compare the package digests with the trusted run summary, then check **all** archives
   using the commands below. Stop on any mismatch. A matching local checksum alone
   cannot establish who published an archive.

| Runner and target | Archives inside one verified download |
| --- | --- |
| macOS 15, Apple silicon (`macos-arm64`) | `Ichor-<suffix>.zip` (editor with CLI, service and speech helper), `Ichor-Player-<suffix>.zip`, `Ichor-CLI-<suffix>.tar.gz` |
| Ubuntu 24.04 (`linux-x86_64`) | `Ichor-CLI-<suffix>.tar.gz` for headless authoring, service, installer and terminal play. [Desktop build and distribution status](#linux-desktop-blocker). |

The suffix is the application version, target and first eight commit digits,
for example `0.1.0-macos-arm64-5bdda35d`.
Both targets use system libraries listed in the manifest. Other hosts are unqualified.
Do not install `candidate-*` (unverified transfer, one day) or `blood-*` (diagnostics).

### macOS

From the folder containing one Mac build, check the archives first.

```sh
shasum -a 256 -c Ichor-*.sha256
```

```sh
ditto -x -k Ichor-[0-9]*.zip .
ditto -x -k Ichor-Player-*.zip .
tar -xzf Ichor-CLI-*.tar.gz
open Ichor.app
open "Ichor Player.app"
```

You can also move both apps into Applications. Use a Metal-capable Mac and follow
[Work from Finder](../../docs/getting-started.md#work-from-finder).
Development apps are **ad-hoc signed**. Gatekeeper may block downloads without
Apple notarization. Follow [Apple’s safety guidance](https://support.apple.com/en-us/102445)
for a known, verified source. Keep system protections enabled. Prefer a notarized release
for ordinary distribution.

### Linux

From the folder containing one Linux build, run `sha256sum -c Ichor-*.sha256`.
After it succeeds, run `tar -xzf Ichor-CLI-*.tar.gz`. Keep all three binaries together.

### CLI on either host

```sh
cd Ichor-CLI
game="$(mktemp -d)/Lantern"
./ichor new "$game" --headless
./ichor status "$game"
./ichor close "$game"
```

Ichor itself is already compiled. Building a game's Blood source still needs
[Blood 0.0.26 and native tools](../../docs/research/blood-setup.md).
Finder can locate the standard `~/.blood/bin/blood` install. For Linux use Clang and LLD.
Follow [the starter](../../docs/getting-started.md#start-a-project) with `./ichor`
in place of `build/ichor`. Only grant code execution to trusted projects.
[Installed game playback](../../docs/getting-started.md#package-and-install-locally)
uses `ichor-install play` or the Mac player and needs no compiler.

## When checks run

The [workflow](../../.github/workflows/blood.yml) runs on native Ubuntu and macOS.
It cancels superseded PR runs. Choose **Run workflow** or use the GitHub CLI.

```sh
gh workflow run blood.yml --ref main -f mode=focused -f platform=both
gh workflow run blood.yml --ref main -f mode=full -f platform=both
gh workflow run blood.yml --ref main -f mode=package -f platform=macos
```

Use `both`, `linux` or `macos` for each mode. Manual runs never publish releases.
`mode=full` replaces the former `full` checkbox in manual dispatch requests.

| Event or mode | Automated checks |
| --- | --- |
| PR, push to `dev`, `focused` | Dependency integrity, SDK and template freshness, workspace check and lint, native regressions for transactions, input privacy, bsqlite, catalog, seeded histories and scene model. Build regular CLI and service in dev mode. Exercise IPC grants, Debug rejection, launcher and reopen. |
| Push to `main`, release tag, `full` | [Compiler probes B-01 through B-08](../qualification/), generators, check and lint, all headless native suites plus Mac memory UI tests, optimized production and separate dev tools, real integrations, export, storage restart, [two-client pilot and replay](../../verification/), packaging and download verification. |
| `package` | Validate the lock and build, scan, package and verify the release configuration. Omits the compiler probes, workspace test suite and pilot. The manifest records this narrower scope. |

All three modes run `plan` (version, whitespace, contract definitions, matrix, queue and
progress tests) and `policy` (actionlint, CI and packaging harness tests, advisory checks).
Blood 0.0.26 has no formatter. Keep the existing `check (ubuntu-24.04)` and
`check (macos-15)` contexts. If a ruleset requires the retired `contract-projection`,
replace it with `plan` for consistency checks. Add `policy` to require the advisory gate.
The workflow does not change repository settings.

Focused and full runs also execute the [native tool and progress checks](../../integration/README.md#selection).
Compare `driver-inventory.json` with `tooling.json` and `smoke.json` or `process.json` in the evidence.

### What verified means

- Build the production binaries once per target. Scan the file set and development markers
  with positive controls. Full CI reuses the scanned server for the pilot, checks source
  and binary hashes, and builds the planted fault separately. Native verdicts must
  cover every discovered name exactly once without skips or cached results.
  Blood 0.0.26 lists names before resolving case counts. Register seeded
  workspace tests in [the seeded fixture list](native/verdict.blood) for all eight default seeds. Other
  workspace tests must run one case each.
  The [debugger integration](../../tests/source_debug/README.md) requires both
  launches on the same breakpoint to stop, step and exit.
- Stage only the permitted binaries, app metadata, resources, signatures and notices.
  Check private paths and development markers. Sign before archiving. Upload the candidate
  with its manifest and SHA-256 file.
- A separate native `verify` job downloads that candidate. It checks the Actions digest,
  commit, compiler, lock and package hashes. It checks every extracted path, mode,
  architecture, library and Mac signature in a fresh directory. No Ichor rebuild.
- Outside the checkout, use a temporary home to start the real service, inspect JSON-RPC,
  close and reopen, build and play the 2D roguelike, 3D shooter and starter, then package,
  verify, install, play and resume a save with the original project and export moved away.
  The Mac checks include the bundled service and CLI, both app entry points and speech
  helper argument handling. An active console and Metal enable window observation by PID.
- Recheck hashes after smoke and upload the **unchanged** archives with the verified
  receipt and checksums. Inspect the JSON for what actually ran. A verified download
  does not grant a shipping profile or qualify a game for distribution.

Full Mac runs also check the [CPU-only fixture](../platform/README.md#scope)
and its negative controls in temporary storage. No performance thresholds or hardware
claims follow from those samples. The [offscreen scenarios](../../editor/README.md)
run when Metal is available.
Missing Metal or interactive display access does not count as a graphical pass.
If a hosted job is cancelled before it starts, check its annotations and rerun that job.
Repeat the whole run if its one-day candidate has expired. Check warnings and the
separate `blood-*/evidence.tar` for skipped integrations, commands,
native results, failures and replay traces. Keep diagnostics separate from releases.
Replay scripts use original absolute paths. Reproduce locally for live working copies.
[Manual QA](../platform/README.md#manual-beta-checks) still covers visible UI and input,
real audio and microphone permission, device combinations, power loss, performance and
installation on a clean machine with the platform's security checks enabled.

## Reproduce locally

For ordinary builds use [Getting started](../../docs/getting-started.md#build).
Run `blood pkg fetch`, then `sh tools/build.sh release` for the optimized CLI tools,
`sh tools/build.sh desktop` for both Mac bundles too, or `sh tools/build.sh dev`
for release tools plus the separate Debug pair. Keep incremental stores for editing.

For CI parity, start in a fresh checkout with no `build/`. Use Git, curl, zip, unzip (including zipinfo), Python 3.10+ for the agent benchmark,
tar and the [native prerequisites](../../docs/research/blood-setup.md). Full runs
require [LLDB to launch a child](../../tests/source_debug/README.md). Ubuntu uses
Clang and LLD 18, LLDB with its Python bindings and
[the Ubuntu runtime security baseline](../../.github/actions/blood/action.yml).
On macOS use Xcode Command Line Tools. The [installer](install.sh) creates a private
compiler. For saved inputs use `sh tools/ci/install.sh NEW_DIR BLOOD_GIT_DIR ARCHIVE`.
Use a private temporary parent outside Git checkouts. The compiler rejects
in-tree stores. For packaging use a build shell with `umask 022` so the
released executables have the required mode 0755. Keep evidence private.

```sh
set -eu
work=$(mktemp -d)
sh tools/ci/install.sh "$work/blood"
export PATH="$work/blood/compiler/bin:$PATH"
export BLOOD_PKG_OFFICIAL_REPO="$work/blood/source"
export BLOOD_PKG_CACHE="$work/blood/pkgs"
git ls-files --error-unmatch package.lock
git diff --exit-code HEAD -- package.lock
export GITHUB_SHA=$(git rev-parse HEAD)
export SUITE=full
export ICHOR_REQUIRE_SOURCE_DEBUG=1
export ICHOR_CI_TOOLS="$work/tools"
sh tools/ci/build-tools.sh "$ICHOR_CI_TOOLS" ichorci progress ichorplatform probes delivery policy
"$ICHOR_CI_TOOLS/probes" --out "$work/probes" --blood-src "$BLOOD_PKG_OFFICIAL_REPO"
sh tools/ci/check.sh --full --out "$work/workspace"
git diff --exit-code HEAD -- package.lock
```

For a focused run, omit the probe command and `--full`, and stop here.
For package-only checks, set `SUITE=package`, omit the probe command and
replace `--full` with `--package`. To exercise development packaging from either
release build, leave release tag and signing credentials unset.

```sh
if [ "$(uname -s)" = Darwin ]; then
    sh tools/desktop/macos.sh
    "$ICHOR_CI_TOOLS/ichorci" speech
else
    "$ICHOR_CI_TOOLS/policy" --native build
fi
"$ICHOR_CI_TOOLS/delivery" build "$work/candidate" --scan "$work/workspace/release.json"
"$ICHOR_CI_TOOLS/delivery" verify "$work/candidate"
```

See [record checks](../../AGENTS.md#records-and-generated-files) for local documentation
and generator commands. The [native runner](native/main.blood) keeps tool
packages outside the application workspace. The [policy checker](policy/)
uses its own locked Blood YAML package. Its lock is regenerated in isolation
and compared before offline fetch. Use curl 8.3+ for authenticated GitHub
queries. After building the tools above, run the offline controls from the root.

```sh
for package in tools/ci/native tools/ci/policy tools/ci/delivery tools/qualification/runner tools/platform/native PROGRESS/native; do
    (cd "$package" && blood check --frozen && blood lint --frozen && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native --frozen)
done
```

## Integrity and advisory coverage

- [Pinned inputs](../qualification/manifest.json) cover Blood 0.0.26, its source
  commit and host archive SHA-256. The installer checks the Git objects, commit,
  upstream archive verification and receipt on cache hits too. Resolve manifests
  without the lock, compare canonical bytes, verify versions, sources, BLAKE3
  hashes and test-only `pkg/verify`, then fetch offline.
- The [cache](../../.github/actions/blood/action.yml) holds just the archive and
  source bundle. Its key includes OS, CPU, toolchain, lock, pins and setup scripts.
  PRs cannot save it. Never share compiled stores, credentials or test verdicts.
- [Advisory scans](policy/) resolve immutable Actions pins to release tags and
  check GitHub's reviewed and malware feeds. OSV checks the Blood source commit
  and, for Linux packages, the exact Ubuntu source package versions behind libraries
  reported by the ELF loader. High or critical findings, malware, any Blood commit
  match or a failed query block the run. Inspect other reported findings too.
- The hosted Linux image must have at least `libc6` `2.39-0ubuntu8.13` for Ubuntu
  24.04. The setup step logs and applies [USN-9730-1](https://ubuntu.com/security/notices/USN-9730-1)
  from Ubuntu packages when needed. This does not update the Blood toolchain or
  bundle glibc. Keep the destination OS patched.
- Integrity checks cannot rule out vulnerabilities. There is no comprehensive
  Blood package feed. Commit matches may be absent. Static libraries, runtime-loaded
  plugins, Apple frameworks, internals of bundled tools and Actions, and diagnostic
  wgpu binaries fall outside these scans.

## Linux desktop blocker

Run `gh workflow run blood.yml --ref main -f mode=linux-desktop -f platform=linux`
on a disposable GitHub-hosted runner. This separate [reproducer](linux-desktop.sh)
installs Wayland/XCB and text headers, Clang/LLD 19 for C23 `#embed`, Vulkan and
checksum-pinned wgpu-native v29.0.1.1. It attempts **both** release builds
and exits nonzero if either fails.

The [Ubuntu 24.04 reproduction](https://github.com/ricky-yosh/Ichor/actions/runs/51280170917/job/158405648234)
failed both builds under an earlier release. In 0.0.26,
[Rune's Linux shell](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/linux/ui_linux.h#L87-L95)
uses a data section for ELF dependencies, avoiding the previous inline
assembly conflict. Keep the [compiler's external package restrictions](https://github.com/anomalyco/blood/blob/v0.0.26/compiler/emit/native/compile.blood#L16).

In a local Debian scratch build with Blood 0.0.26, the release editor and
player both linked and returned successfully from `--help`. The editor
opened on a private X11 display. The player GUI remains untested in this run.

The [Ubuntu 24.04 diagnostic](https://github.com/ricky-yosh/Ichor/actions/runs/52661181611/job/162969660699)
at `549b3b4` verified all 15 packages, built both release binaries, confirmed
a dynamic dependency on `libwgpu_native.so` for each and ran both with
`--help`. This resolves the earlier build failure. Linux distribution
remains headless until both desktop apps pass native runtime and packaging
qualification. Neither command-line startup nor a stub build exercises
a window, GPU rendering, input or accessibility.

## Create a release

1. Review the intended commit on `main`. Keep the numeric [Build version](../../engine/support/records.blood)
   and [bundle version](../speech/Info.plist) identical. Restrict release tags and secrets to
   trusted maintainers before enabling distribution. The workflow uses the repository's
   `GITHUB_TOKEN` for releases. Only `publish` requests `contents: write`.
2. Choose the Mac signing level below. Push a new tag on that reviewed commit only
   when authorized to publish. The format is `vMAJOR.MINOR.PATCH` with an optional
   SemVer prerelease such as `v0.1.0-beta.1`. No build metadata suffix. The numeric
   version must match the source. The tag commit must be in `origin/main` history.
3. Monitor both full builds and both download checks. [Promotion](delivery/release.blood) rechecks
   both manifests, versions, commit, suite, archive hashes and tag resolution.
   [GitHub Release creation](https://cli.github.com/manual/gh_release_create) requires
   the existing tag. It uses generated notes, marks prereleases and uploads the same
   four archives plus two manifests and two checksum files. No rebuild or automatic
   tag creation. A manual run, even on a tag, cannot publish.

### Mac credentials

Only the Mac packaging step on a tag push receives these **GitHub Actions secrets**.
Never commit keys, add them to caches or print them. Configure only complete sets.

| Configuration | Manifest and behavior |
| --- | --- |
| No secrets or ordinary branch builds | Development packages use `ad-hoc` signatures. PRs do not sign or publish. Linux is `unsigned`. |
| `MACOS_CERTIFICATE_BASE64`, `MACOS_CERTIFICATE_PASSWORD` | `developer-id`. Single-line base64 of a password-protected PKCS#12 containing one valid Developer ID Application identity and private key. |
| Above plus `MACOS_NOTARY_KEY_BASE64`, `MACOS_NOTARY_KEY_ID`, `MACOS_NOTARY_ISSUER_ID` | `notarized`. Single-line base64 of the App Store Connect team API key (.p8), key ID and issuer ID with notarization access. |

Use a Mac runner with Xcode and Apple service access for distribution signing.
[Signing](delivery/signing.blood) uses a temporary keychain, hardened runtime and timestamps
for Developer ID. Only the editor and speech helper request audio input.
[Notarization](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow)
submits all shipped executables and staples both apps. Standalone tools use an
online ticket check. Incomplete credentials, rejection or failed verification stop
the release. Without secrets a tag can publish explicitly ad-hoc Mac packages.
