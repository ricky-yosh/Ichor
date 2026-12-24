# Blood evidence experiments and implementation gates

The [setup checks](blood-setup.md) demonstrate a working compiler
on Linux x86-64 and macOS arm64. [Development runs](../../PROGRESS/blood-runs.md)
exercise subsets of [B-01–B-08](blood.md). Qualify ABI, ownership, module and
platform support separately for the claimed target. Register the compiler/runtime
version, source and build artifact, target/device,
flags, prerequisites, expected outcomes and reproducible commands before
running a probe. Retain raw diagnostics, logs and artifacts. A result
applies only to its pinned profile.

| Gate | Proposed minimal experiment and observable success | Decisions unlocked / fallback if unavailable |
| --- | --- | --- |
| B-01 Toolchain and project | Create a minimal project with two modules and a small test; compile debug/release, link, run, capture structured source diagnostics for one intentional failure. Build with available debug symbols, attempt a breakpoint at a known source line, verify binding/stack/locals or explicit unsupported, and repeat with mismatched build/source identity (reject stale symbols). Edit one dependency, rebuild and identify actual changed input/artifact; clean-build and compare normalized package manifest. Repeat in fresh CI-like environment without hidden machine dependencies. | Project model, incremental compilation strategy, source mapping, target Q1. If no incremental build API, evaluate explicit rebuild/restart; no compiler-specific syntax until verified. |
| B-02 Layout and ownership | Allocate and mutate a representative component and opaque resource; measure alignment/representation using language-supported methods; move/alias under documented semantics; destroy/stale handle; verify exactly-once release and rejected stale use through engine-level handle contract, including partial initialization. | ECS storage, resource lifetimes, serialization separation. If language ownership cannot enforce a boundary, evaluate explicit scoped handles/copying and serial access; don't infer memory-safety properties. |
| B-03 FFI and linking | Build a small benign foreign library and adapter with documented ABI, pass primitives/structs/arrays, manage caller/callee allocation, report errors, invoke callback with declared lifetime/thread affinity, then stop callbacks and tear down. Test static/dynamic linkage and package dependencies on intended target where supported. | Backend candidate integration, GPU/device bindings. If unsupported, evaluate native Blood implementation or supported IPC/process boundary and measure overhead; do not assume zero-copy or safe unload. |
| B-04 Scheduling and concurrency | Execute dependency graph with serial reference and supported parallel execution, conflicting/disjoint data accesses, cross-thread command publication, cancellation and shutdown. Compare declared semantic observations, test no overlap with opaque exclusive lane, run a bounded audio-style producer/consumer fixture with declared policy. | Scheduler/task architecture, thread-affine callbacks, audio/render integration. Serial reference remains an option; no universal parallelism promise. |
| B-05 Schemas and persistence | Register two component schemas and a typed operation with stable IDs; export catalog and validate request/result/error, rename a field with migration, preserve unknown optional source field, reject unknown required field and malformed input without partial mutation. Inspect a pinned authored scene and a live observation through one authorized projection. Register a semantic inspector/viewport descriptor with bounded query/operation refs, export and migrate its schema, bind it to a compatible local host descriptor, and reject unknown host/schema or missing capability without mutating engine/layout state. | Registry generation/manual descriptors, scene/save schema and GUI/CLI metadata. Use explicit typed descriptors if reflection/codegen unsupported. |
| B-06 Module lifecycle and reload | Register a game module and service, exercise dependency/initialization failure and clean unwind; record host-approved trust/provenance class and deny unverified capabilities. Edit code, compile a new version, compare restart or supported reload, preserve state only via explicit compatible migration. Reject incompatible reload and retain last-good operational state; quiesce callbacks and resources before unload if dynamic unloading is actually supported. | Game/plugin/module loading, hot reload tiers and debug symbol mapping. Restart is baseline fallback; no native hot unloading promise. |
| B-07 Platform and native viewport | Probe monotonic/virtual time, filesystem permissions and atomic replace, window/focus/DPI/lifecycle, input actions, GPU surface and offscreen capture, audio output/offline mode and networking/process transport. Render a minimal scene through a backend-owned renderer into a native viewport, detach/resize and recover from device/surface loss; compare capture provenance, not raw handle IDs. Run one headless command path without display/audio device. For an optional remote profile, separately demonstrate authenticated encrypted transport, explicit exposure/scope, expiry/revocation and reconnect with new authorization epoch, lost-response outcome reconciliation, and authorized artifact transfer with hash/provenance; reject unauthorized/stale credentials and wrong-target access. Missing remote evidence does not block local qualification, but never qualifies remote. | Q2 services, thin local frontend, optional remote transport and viewport strategy. If shared native surfaces unavailable, evaluate backend-owned offscreen artifact/stream with explicit latency/copy cost; no cross-process GPU sharing assumption. |
| B-08 Diagnostics, numeric and timing | Run named deterministic input/RNG fixture in fresh processes/configurations with logged numeric policy; perturb worker completion where supported and report first divergence. Verify source/symbol binding for optimized and debug build variants (optimized-out values explicit). Capture CPU and supported GPU timing in separate clock domains, allocation/resource counts and instrumented/uninstrumented overhead. | Determinism tier and performance budgets; unsupported clocks/measurements are explicit, not zero or pass. |

## Test tooling

Use the [released runner checks](blood-verification.md#reproduce-the-checks)
to establish test selection, failure detection and replay on the pinned
toolchain. Add a small failing and corrected property to the B-01 test
exercise. Keep source diagnostics and debugger checks separate. For B-04
compare modeled schedules with real executor traces. For B-05 generate
invalid schemas and compare actual typed results. For B-07 exercise
real process reset, transport loss and restart. A test package passing
on the development host cannot qualify a target.

## Sequencing and stopping rules

Record results per mechanism. [M3](../../PROGRESS/milestones.md#cross-stage-checks)
requires B-05 for the command schemas and B-07 for the local headless
path. Exercise the selected transport, restart and file access with the
display and audio devices absent. A schema round trip or an in-process
mock alone cannot qualify that path. Keep real viewport, device and
remote evidence separate.

1. Identify the first candidate toolchain/target and confirm access to its SDK (B-01).
2. Run ownership, FFI, concurrency, schema and module probes in isolation (B-02–06); an absent capability triggers an explicitly scoped fallback experiment, not a change to the full product vision.
3. Qualify device/headless/native viewport and transport paths (B-07), then evaluate numeric and measurement behavior (B-08).
4. Only after those prerequisites, select and measure actual candidate backends using the same owned contract fixtures and build/package requirements. [Platform ladder](../architecture/delivery/qualification-design.md) governs claims.
5. Repeat affected probes when compiler, adapter, SDK or minimum target changes. Record unsupported, incomplete and failed separately. An implementation decision requires a retrieved specification or actual experiment result with exact scope; design review can proceed before target qualification.

The experiment suite should be small and independent of the engine itself: it tests available language/platform mechanisms, not the complete engine. A pass is evidence that the mechanism works in the recorded environment; it does not demonstrate a finished Ichor integration.
