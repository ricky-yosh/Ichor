# Code-first project workflow

**Status: proposed, evidence-gated.** This page closes the end-to-end gap between
the existing authoring/session, runtime, verification, and export contracts. It
does not define a second project, revision, job, module, or artifact protocol.
Blood source is the normal authoring surface; scene/content documents remain
typed complementary data. All operations are available headlessly through the
shared CLI/JSON-RPC authority, with the GUI as another client.

## Intended lifecycle

```text
create template → reconcile source snapshot → compile/check
       ↓                  ↓                 ↓
 project identity   diagnostics + digest   catalog publication
       ↓                  ↓                 ↓
 run/test/replay ↔ dev code reload/debug ↔ pinned export/package
```

The project record names source roots, Blood/toolchain identity, engine/API
revision, target profiles, build configurations, module dependencies and
generated metadata. `project.create` is idempotent and returns a project
revision; it must not claim that the template compiles. A file edit is adopted
only by an explicit reconcile/import operation, producing a content-addressed
source snapshot with hashes and diagnostics. Build, test, run, reload and
export take pinned inputs. To bootstrap a new importer, compile against
declared prerequisites and [stage a compatible build and generation](../delivery/release-trace.md#m4--build-together)
before activation. A failed check leaves the last valid catalog and
running build untouched.

Compilation is a job with structured diagnostics (source URI, range, stable
code, severity, related spans, compiler/toolchain digest and remediation),
not a log scrape. Compilation first creates a **candidate catalog**. Only a
successful, compatible validation may promote it to the active catalog used by
the running build; an incompatible compile remains candidate-only and cannot
change that build's active catalog. The existing `AG-JOB-*`, `SES-CATALOG-013`,
`SVC-SCRIPT-001`, `CONTENT-*`, and `EXPORT-*` contracts remain owners of their
respective semantics.

## Development reload and debugging

Code reload is opt-in development behavior, separate from asset hot reload.
The proposed baseline is restart-and-load from a validated candidate.
Only successful activation changes the running catalog.
A state-preserving swap is optional and permitted only after Blood
probes establish module unloading, ownership, callbacks and safe-point
concurrency (B-02/B-04/B-06); it is never inferred from a file watcher. For a
supported swap, the runtime quiesces affected systems at a scheduler safe point,
validates the candidate module/API/schema and ownership set, transfers only
explicitly declared durable state (or reports reset), and atomically swaps
registrations. Compile/schema/dependency/state-transfer failure leaves the old
module and active catalog running. A lost reply after the swap is reconciled by
querying the authoritative reload job/outcome; it does not roll back a
successful post-commit swap. Release profiles omit reload handlers and reject
raw reload requests.

Debugging must resolve compiled source maps and symbols from the exact build
digest. A development debug session can set/clear a source location
breakpoint, pause at a scheduler boundary, inspect a bounded call stack and
locals projection, step, and continue. Breakpoint binding, unavailable symbols,
optimized-out values, pauses, and exceptions are explicit statuses. Debug
actions are capability-gated and traceable; they cannot mutate state except
through the named debug operations already governed by session rules.
Distinguish source-level stepping from a [simulation Step](../tooling/session-design.md#pause-and-step).
A debugger stop inside a tick cannot authorize editing provisional state.

Distribution packages compiled code, generated metadata, native/plugin
dependencies, and cooked content according to the pinned export tuple. Symbols,
source maps and diagnostics are separate authorized artifacts linked to the
same manifest, so a shipped build is runnable without the source tree while a
release can still be diagnosed from retained provenance. This reuses
`EXPORT-001–006`, `QUAL-08/09`, and `VER-ART-*`; it does not promise a target
or ABI before Blood qualification.

## Residual end-to-end contracts

Run the M4 source and catalog checks through the regular CLI and a second
authorized JSON-RPC client with the editor absent. At M6 repeat both checks
with the CLI and real editor under [SES-CONVERGE-012](../tooling/session-design.md#testable-contract-ids).
Compare the same authorized revisions, hashes and catalog digest after
reopening. A headless result leaves editor parity unverified.

Record the fixture manifest, source/product hashes, toolchain and target
profile, job and transaction IDs and [outcome](../../../PROGRESS/evidence.md#what-a-status-means)
for each run.

| ID | Missing observable check | Success criteria and reused owners |
| --- | --- | --- |
| `E2E-CODE-001` | Bootstrap and source adoption | Create a project from a template, reconcile a changed source tree and reopen it in both [clients for this stage](#residual-end-to-end-contracts). Require identical project and source revisions and hashes. Retry after a lost acknowledgement is idempotent. A conflicting external edit is explicit and never silently adopted. Reuse `AG-JOB-001`, `SES-CONFLICT-005`, `SES-RETRY-006` and `AG-EDIT-001`. |
| `E2E-CODE-002` | Compile-to-catalog publication | Compile valid and invalid modules from pinned source snapshots. Invalid code returns bounded, source-mapped diagnostics and leaves the prior catalog and build unchanged. [Race the paired activation](../delivery/release-trace.md#m4--build-together). Successful activation atomically publishes compatible descriptors discoverable by both [clients for this stage](#residual-end-to-end-contracts). Reuse `SES-CATALOG-013`, `EXE-PLUGIN-001–003` and `AG-JOB-002`. Check scheduled invocation separately at M5 with `SVC-SCRIPT-001`. |
| `E2E-CODE-003` | Code hot reload | First prove restart-and-load from a newly compiled active catalog. Only a profile qualified by B-02/B-04/B-06 may run the optional safe-point state-preserving path. Inject compile, dependency, state-transfer, mid-reload, and lost-ack failures: candidate-only failures leave the active catalog and old module running; a post-commit lost ack is reconciled to the successful job and never rolled back. Release build rejects the operation. Reuse `EXE-PLUGIN-001–004`, `EXE-BARRIER-001`, `SES-DEBUG-011/015`, and `QUAL-06` for teardown only; reload compatibility and swap are this E2E check’s oracle. |
| `E2E-CODE-004` | Source-level debug continuity | Compile with symbols, bind a breakpoint to a source location, pause/step, and inspect authorized stack/locals; repeat with missing, stale, and optimized symbols. Exact build/source digest is required, and all debug actions appear in the trace without changing ordinary replay evidence. Reuse `SES-DEBUG-011/015`, `VER-REPLAY-001–005`, `VER-ART-001–002`, and `AG-DEBUG-001`. |
| `E2E-CODE-005` | Code-to-distribution closure | Export a runnable development and release package from one pinned source/content/toolchain tuple. Check [release closure](../delivery/distribution.md#release-closure). Verify generated metadata and required code dependencies are manifest-listed, source is not required at runtime, symbols/maps are separately retrievable, and a failed or stale export preserves last-good. Reuse `EXPORT-001–006`, `QUAL-01/04/08/09`, and `CONTENT-006–008`. |

## Blood probes and evidence gates

No implementation claim follows from these contracts. Blood is currently
unreleased in this repository, so the following existing probes gate the
workflow: **B-01** must compile/link/package/debug a minimal program in a clean
process and CI; **B-02/B-03** establish ownership, layout, FFI and teardown;
**B-04** establishes safe-point concurrency and cancellation; **B-05** tests
descriptor generation/serialization/migration; **B-06** tests module
registration, dependency failure and unwind; **B-08** tests optimization/numeric reproducibility and profiling; B-01/B-08 verify debugger and symbol/source-map binding to the exact build. B-07 is additionally
required for the services explicitly needed by each target profile (including clock/files for headless, no mandatory window/GPU/audio device for simulation-only). Record compiler/runtime version,
flags, target, commands, expected/observed output, environment fingerprint,
logs and artifacts using the status vocabulary in [Blood research](../../research/blood.md).

Primary-source precedents are deliberately limited: Origin Engine documents a
prebuilt-engine `og` CLI, API discovery and native/browser hosts ([README](https://github.com/originai-game/origin-engine/blob/main/README.md)); Godot's
command-line guide documents headless execution and build-type-specific command
availability ([evidence register](../../research/architecture-evidence.md)).
These support headless/code-first workflow shape, not Blood ABI, debugger,
reload, or distribution capability. The retrieved Godot debugger page was retrieved from ref 4.3 with file blob `2e387ce3f981202d1c5b0ab9ba50ba96a9402dea` at
[`tutorials/scripting/debug/debugger_panel.rst`](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/scripting/debug/debugger_panel.rst)
and documents breakpoint, stack, step, break and continue behavior. Cargo's
project-layout precedent is pinned to blob `c4360af019ce4dcaaa94df058956510f0738d0b3`
at [`project-layout.md`](https://github.com/rust-lang/cargo/blob/d73d2caf9e41a39daf2a8d6ce60ec80bf354d2a7/src/doc/src/guide/project-layout.md)
(release commit `d73d2caf9e41a39daf2a8d6ce60ec80bf354d2a7`, Cargo 0.86.0 tag).
The existing Origin Engine link is a moving `main` ref, not a pinned blob;
use it only as an unpinned shape precedent. None of these sources establishes
Blood reload or ABI support. Require reproducible results from the
[applicable probes](../../research/blood-experiment-plan.md) for each claim.
