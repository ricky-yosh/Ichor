# Build, export, and distribution

An export is a reproducible transformation from one immutable input tuple into a
runnable artifact plus a manifest. The tuple is
`(project_snapshot, content_generation, engine_revision, target_profile,
build_configuration, toolchain_environment, importer/codec implementation
digests)`. `project_snapshot` identifies the authored source/configuration and
`content_generation` identifies the complete catalog/product manifest selected for
the build; neither may be resolved from mutable “current” state after the build
starts. The export manifest records this tuple, exact product hashes, dependency
closure, normalized package-entry hashes, and permitted nondeterministic metadata.
Validate each product’s recorded source hash, recipe and dependency closure against the pinned project snapshot, not just membership of the pinned generation. An export must fail if any selected product is absent, invalid, incompatible, or
from another generation. For a historical build require the matching
project snapshot and generation. Validate current distribution rights,
required notices and [runtime roots](release-trace.md#m4-and-m7--find-every-runtime-dependency)
for both historical and current outputs. Never substitute a newer product.

The project supplies the shipping recipe. Exclude the
[personal preview selection](../presentation/presets/inspection.md#workspace-selection)
and [one-run overrides](../presentation/presets/resolution.md#choose-the-preset-first)
from the export inputs. [Comparing Final to a package](../../research/presets/targets.md#a-comparable-target)
reads that recipe without editing it.

Record preview/export provenance at request and completion: immutable input tuple (plus world incarnation, observation/tick and render history for live previews), job/artifact ID and content hash. Compare against the currently requested inputs and mark current, stale (historical but valid), unavailable or failed explicitly. A current-only export validates the tuple at start and publication and rejects an intervening change; an explicitly pinned historical export may complete with a stale marker. Neither silently refreshes to a different tuple. GUI and CLI show the same provenance/status; failed or stale jobs never masquerade as the current artifact.

```text
project + engine + target profile
             ↓ validate / import / compile
       build graph and diagnostics
             ↓ package / sign if needed
 runnable artifact + manifest + symbols
```

The same build/export operation should be available to the GUI, regular CLI, and agent JSON-RPC tools. GUI progress and logs reflect shared authoritative build state; automation must not need GUI interaction. Package assembly always writes a fresh staging tree, validates that every staged file is manifest-listed and every manifest entry exists with the expected hash, then atomically publishes the artifact (for example by rename/swap). Failure, cancellation, or crash **before** the commit point publishes no new artifact and leaves the previous publication intact. A commit completed before reply loss remains valid; recovery reports the committed artifact identity, not a failed rollback. A stage or prior artifact is never silently presented as the next successful output. Development builds can retain source maps/symbols, reloadable assets, and diagnostics. Release builds should apply target-specific optimization, asset packaging, permissions/entitlements, signing, and validation where relevant. Keep debug symbols and build manifests separable from the distributable while retaining a way to reproduce and diagnose a release.

Distribution is broader than creating an executable: desktop archives/installers, web hosting bundles, mobile packages, and console submission artifacts have distinct conventions. Ichor should provide export profiles and validation hooks, while store accounts, signing identities, and console SDK credentials remain user-controlled inputs. Engine packaging must preserve third-party license notices and dependency provenance.

## Recommendations for review (not approved decisions)

- Define export as a deterministic, inspectable, target-specific build graph with a machine-readable manifest and structured diagnostics.
- Provide development and release profiles, reproducible toolchain/configuration capture, and build steps callable outside the GUI.
- Separate project-level export configuration from the underlying build-system implementation. Preserve a path for custom toolchain backends and platform packaging hooks.
- Make outputs explicit: runnable payload, asset bundle(s), manifest, symbols/diagnostics as separate artifacts, and signing/package metadata as target requires.
- Treat the package manifest as the closure authority: undeclared files are an export error, and removed inputs must remove their prior package entries.
- Apply the [QUAL-08 and QUAL-09](qualification-design.md#future-contract-tests)
  reproducibility and undeclared-file checks to package output. Link the
  evidence from the export result. Qualifying an installed product also
  requires lifecycle tests on the target.

## Export contracts

These stable IDs apply to GUI, CLI, and headless/RPC exports:

- `EXPORT-001` — resolve and record the immutable input tuple, including project snapshot, content generation, engine/target/build revisions, toolchain environment, and importer/codec implementation digests; reject mutable or mixed-generation inputs.
- `EXPORT-002` — assemble in a fresh staging tree, validate exact manifest closure and hashes, and atomically publish only after all validation/signing steps succeed; failed or interrupted builds before publication leave the previously published artifact unchanged; crash after commit resolves to the committed identity.
- `EXPORT-003` — Build twice from the same tuple and pass the normalized
  package comparison in `QUAL-08`. Record permitted nondeterministic fields
  and any differing inputs. For [M7 export isolation](../../../PROGRESS/presets.md),
  hold the entire export tuple including the target profile fixed. Start
  each run from the same Balanced baseline. Change only the saved preset,
  request a one-off Final preview or override one Balanced field for the
  session, one case per run. Export while each choice is active. Require
  identical shipping recipes, selected products and normalized package hashes.
- `EXPORT-004` — remove an input and rebuild. Compare the entire staged tree and published package to the new manifest. Require no stale or undeclared files, applying the file check from `QUAL-09` to export output. Record install, update and uninstall evidence separately.
- `EXPORT-005` — fail before publication on a stale product outside the pinned generation, a missing/incompatible product, missing [runtime roots or rights](release-trace.md#m4-and-m7--find-every-runtime-dependency), incomplete dependency closure, schema/migration incompatibility, or content-generation mismatch, with structured diagnostics naming the input and revision.

- EXPORT-006 — start a current-only export of revision N, edit/reimport while packaging and assert stale rejection/no replacement; repeat as explicitly pinned historical export and assert artifact tuple N, a stale marker versus current N+1, and no mixed bytes. Revoke distribution rights separately and require refusal even for a pinned build. A failed job and a previously valid artifact are individually labelled.

## Release closure

For [E2E-CODE-005](../runtime/code-workflow.md), inspect the release
manifest, actual payload and registered operations. Even a manifest-listed
dependency can be development-only. Exclude the Debug client, development
handlers and fault hooks, [verification tooling](../../../AGENTS.md#model-based-testing),
`pkg/verify`, test runners, host adapters, models and fixtures. Check
transitive dependencies and linked code as well as loose files. Reject
bundled fault controls, test traces, seeds and replay tokens from test runs.
Keep authorized gameplay replay data subject to its own runtime policy.

Check the [native UI boundary](../../decisions-made/native-storage-and-ui.md#editor)
in the packaged dependency graph. Only desktop apps may pull in
`ui.desktop`. Exercise the headless tools without a window toolkit.
Keep editor design media out of the shipped app.

For a release backend, also run [AG-DEBUG-001](../tooling/agent-debug.md#contract-ids-and-reuse)
and [SES-DEBUG-011](../tooling/session-design.md#release-rejection).
A missing CLI command alone cannot establish rejection. The app's
[ordinary diagnostics](../tooling/copy-diagnostics.md#acceptance) require
no Debug authority. They imply no shipped-game logging policy.

## Evaluate

- CMake provides configurable builds and shareable presets ([presets reference](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html)); it may help build native dependencies but should not be assumed to model Blood projects or all exports.
- SDL3 illustrates vendored versus system dependencies and static versus shared builds, with platform-specific caveats ([CMake guide](https://github.com/libsdl-org/SDL/blob/main/docs/README-cmake.md)). Ichor needs dependency provenance and licensing review whichever package strategy it chooses.
- Emscripten has its own build/runtime integration points, including filesystems and asynchronous APIs ([guide](https://emscripten.org/docs/porting/)); web output needs browser deployment validation in addition to compilation.
- Evaluate content-addressed caches, remote build cache, signing integration, and delta patching as scale and platform requirements become clear. These are capabilities to leave room for, not prerequisites to define the product.

## Blood release gates

The actual build graph, linker, native library integration, cross compiler, debug formats, and packaging interface depend on Blood's compiler/toolchain and public ABI. Gate CMake/Ninja/other build backend choice, dependency acquisition, target presets, and supported export list on a working Blood toolchain for each target. Console exports additionally require authorized SDKs and certification workflows. The architecture can define reproducibility, profiles, manifests, and headless operation now without claiming a particular executable layout.

[Read the comparative subsystem research](../../research/subsystems/delivery/distribution.md)

## Release installation and update boundary

**Proposed; not a mandated updater implementation.** Export publication creates an immutable package artifact and manifest; installation and update are separate target/distribution operations, potentially provided by a store, OS package manager or other authorized delivery channel. A qualified release profile names package/version identity, signing/trust source, compatibility constraints, user-data location/retention, update/rollback policy, and who owns commit and recovery.

For supported updates, stage/verify the new package before activation (or use the platform's equivalent documented transaction), preserve a recoverable last-good version according to the declared policy, and never mistake a partially installed package for a successful update. Record precommit interruption and postcommit lost-outcome recovery separately. Versioned gameplay save migration is a game-owned semantic step; preserve the original save and report failure before destructive replacement. No claim that arbitrary stores guarantee atomic rollback or downgrade: unsupported mechanisms or SDK access block that profile's claim. [QUAL-09](qualification-design.md#future-contract-tests) and [cross-release save fixture](../game-development-workflows.md#product-capabilities-surfaced-by-the-traces) qualify the declared behavior, not a universal distribution implementation.
