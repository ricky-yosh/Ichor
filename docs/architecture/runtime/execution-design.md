# Execution, scheduling, and replaceable services

**Status: proposed architecture.** This document proposes the semantic boundary between
the runtime, plugins, and replaceable services. It does not select an ECS, worker
pool, physics solver, scripting VM, or Blood ABI. Those choices remain behind these
contracts.

## Design goals

The runtime owns the authoritative world, clocks, schedule boundaries, lifecycle,
and command visibility. A plugin contributes typed systems, data types, and service
implementations; it does not start an untracked thread or mutate the world from a
callback. A replaceable backend owns its private hot data and algorithms while the
engine owns identities, capabilities, synchronization, errors, and portable data.

The same execution model must work in an interactive process, a headless test,
replay, a server, and a tool session. GUI, CLI, RPC, and agents submit commands;
they do not become another concurrent writer.

## Contract index

The IDs below are deliberately stable, short, and test-oriented. A test report,
trace, or compatibility statement should cite the ID it exercises.

| ID | Contract and acceptance test |
| --- | --- |
| `EXE-TIME-001` | Expose monotonic wall time, simulation time and frame time separately. While paused, frames and maintenance leave the simulation clock and tick fixed. A successful live Step advances one fixed tick and returns paused. Tests can inject virtual time and request bounded runs without sleeping. |
| `EXE-TIME-002` | Fixed simulation consumes an accumulator in `dt` quanta. The runtime has a configured maximum catch-up count and reports whether it caught up, dropped work, or slowed simulation; it never loops without a bound. |
| `EXE-SCHED-001` | Systems register into named schedules and public semantic sets. A graph dump includes stable system/set IDs, phase, access, dependencies, and the reason for every edge. |
| `EXE-SCHED-002` | Declared read/write conflicts cannot overlap. An undeclared conflicting access is a diagnostic or a rejected registration, never an accepted basis for correctness. Unconstrained order is reported as unspecified, not inferred from registration order. |
| `EXE-SCHED-003` | Fixed simulation, frame/update, extraction/presentation, and maintenance/tooling are distinct handoff contexts. A system cannot observe a later context's writes during the current context. |
| `EXE-SCHED-004` | A system whose world access cannot be enforced at runtime (opaque/native/foreign) is rejected or placed on an exclusive scheduler lane that excludes every other world-accessing system and joins in-flight work before entry; declarations alone do not permit concurrent execution. The lane and reason are visible in graph diagnostics. |
| `EXE-BARRIER-001` | Structural changes and external commands are queued and applied only at named safe points. A command has an operation identifier, target-level input revision, world epoch/observation sequence/tick/safe-point ID/phase precondition when state-dependent, validation result, and deterministic application order; stale or invalid commands are rejected with a typed error. Retryable tool commands deduplicate at the same boundary using the [session contract](../tooling/session-design.md), including lost replies. Content generation changes publish through an explicit revisioned safe-point operation. Inject a [failed tick](step-recovery.md) and check no provisional effect escaped. |
| `EXE-CONCUR-001` | The scheduler uses an execution abstraction that can run a serial reference executor and a parallel executor against the same command log. A conformance run pins one backend/build and compares observable state/events under a declared numeric and event-order policy; a mismatch fails with the first divergent tick. Different backend trajectories are a separate portability test. |
| `EXE-DET-001` | Deterministic mode documents its scope (same build/machine, cross-platform, or network lockstep). It controls input order, command order, random seeds, and reductions; fixed `dt` alone is not advertised as determinism. |
| `EXE-PLUGIN-001` | A plugin manifest declares identity/version, API compatibility, trust class, capabilities, dependencies, registration phase, and whether it is restart-only or reloadable. Conflicts and unsatisfied dependencies fail before activation. |
| `EXE-PLUGIN-002` | Lifecycle is `discover → load → register → validate → activate → run → quiesce → deactivate → unload`. Each transition is observable and idempotent where meaningful; runtime systems cannot run before activation or after quiesce. |
| `EXE-PLUGIN-003` | Deactivation first stops new work, reaches a scheduler safe point, cancels callbacks/tasks, removes registrations, and releases owned resources. Failed registration rolls back in reverse order; no live handle points into an unloaded module. |
| `EXE-PLUGIN-004` | Plugin provenance and trust verification are explicit policy inputs; a manifest's trust-class/capability claims are not themselves authorization. Unverified modules cannot receive trusted/native capabilities. |
| `EXE-BACKEND-001` | A service declares required/optional capabilities before world start. The selected backend reports supported dimensions/features and unmet requirements; optional fallback occurs only when the project declared it. |
| `EXE-BACKEND-002` | The engine-facing adapter owns stable handles, units, command timing, query/result semantics, errors, and event visibility. Backend-specific IDs never cross the public boundary. The same fixture runs against every adapter. |
| `EXE-BACKEND-003` | Extra features use a discoverable, versioned namespace with typed operations and an explicit portability requirement. Core code cannot silently depend on an extension. |
| `EXE-BACKEND-004` | Portable snapshots contain engine-owned semantic state and schema/version metadata. Backend-native snapshots and exact replay are separately labelled and pin backend/version/build requirements. |
| `EXE-OBS-001` | Exercise the scheduler internally at M2. Inject virtual time, pause, advance one tick and then a bounded number of ticks. Check stable IDs, graph order, capability status and per-system timings in a machine-readable trace. Distinguish guaranteed order from incidental completion order. |

## Schedules and time

The exported safe-point catalog is versioned; the exact phase topology is still proposed. Replays pin the catalog identity and reject unavailable/incompatible phase IDs rather than mapping unknown names by guesswork.

The runtime constructs a dependency graph within each named schedule. Access
metadata (inferred where Blood permits, explicit otherwise) supplies conflict
constraints; conflict detection alone does not define semantic execution order. Opaque/native systems whose access cannot be enforced run with global exclusion from all world-accessing systems (or registration is rejected), so an explicit declaration is never the sole safety mechanism. Explicit ordering is reserved for actual dataflow or a documented semantic
requirement. Independent systems may run as tasks, and a system may partition
disjoint query batches as data-parallel work. Exclusive systems are an explicit
escape hatch and remain visible in the graph.

A normal frame is conceptually:

1. ingest timestamped device/network/tool commands;
2. run zero or more bounded fixed simulation ticks (`EXE-TIME-002`);
3. run variable frame/update work;
4. extract an immutable presentation snapshot (render/audio/UI consumers do not
   write authoritative state); and
5. run maintenance and publish diagnostics.

Physics, animation, networking, and game rules declare which side of each handoff
they consume and produce. A physics adapter, for example, receives authored body
transforms before its fixed tick and publishes simulated poses/events after it;
rendering interpolates published snapshots. Backend callbacks are translated into
queued events rather than running arbitrary game code on backend worker threads.

During [live pause](../../decisions-made/engine-control.md#pausing-a-live-world),
run authorized tool work at maintenance barriers. A world edit advances
the world revision and observation sequence at the same tick. Trace it
at that safe point. Extract a fresh [presentation snapshot](../presentation/rendering-design.md#testable-contracts)
of the edited pose without advancing gameplay or physics. A live Step
requests one fixed tick. The scheduler's separate bounded test batches
do not change that command's scope.

For each fixed tick distinguish ordered internal phase results from the
[externally committed observation](step-recovery.md#one-tick-one-outcome).
Publish that result after simulation, independently of presentation.
A maintenance transaction already committed at the previous tick stays
visible even if a later Step fails.

Time scale affects simulation time, not monotonic measurement. The overload
policy (catch up, drop, or slow down) is configuration and appears in the trace;
it is not hidden in a platform loop.

## Plugin lifecycle and ownership

Discovery reads manifests without executing plugin code. Registration is a
transaction: type schemas, schedules, commands, assets, and backend factories are
recorded in a private registry, validated for dependency/version/capability
conflicts, then committed atomically. Activation receives a scoped context and
may allocate resources, but all resources, tasks, callbacks, and registrations
must be owned by that context for teardown.

The trust class is explicit: trusted Blood engine/game modules, trusted native
integrations, and optional sandboxed guests are different boundaries. A sandbox
must receive capability-scoped imports and resource limits; it is not a native
plugin with a different file extension. Development rebuild/restart, data reload,
guest-instance reload, and native unload are separate guarantees. Native unload
is not promised until callback cancellation, ABI, and ownership experiments prove
it safe.

Manifest trust class and capabilities are proposed metadata, not proof of
authorization. Signature/provenance and approval policy remain open, but the
host must enforce the selected policy before activation and must not grant trusted
or native capabilities to an unverified module.

## Replaceable backend boundary

The service registry selects a backend after capability negotiation and before
activation of dependent systems. The backend may use internal threads, batching,
or GPU work, but its public operations occur at schedule boundaries and its
threading restrictions are part of the contract. Queries specify which published
state they observe. Events specify the tick at which they become visible.

Physics is the reference case: a fresh world can be rebuilt from portable scene
descriptions after changing adapters, while contact order, resting poses, and
tuning may differ within the contract. Live migration and cross-backend
checkpoint/replay compatibility are separate future contracts. Exact replay pins
backend and version. This preserves the agreed direction that game code targets
Ichor's physics API rather than a solver API.

The registration and capability-negotiation shape applies to rendering, audio, networking, and asset import, but hot interfaces, clocks, threading, queueing and failure/lifetime policies are service-specific (see [service contracts](../service-contracts.md)): common
semantics and capability negotiation at the engine boundary; backend-owned hot
implementation; namespaced extensions for non-portable features.

## Tradeoffs and unresolved choices

Several named schedules make fixed/frame/tool permissions and diagnostics clear,
at the cost of handoff synchronization and less cross-boundary optimization. A
single global graph can optimize more, but makes lifecycle and ownership harder to
reason about. Automatic access inference is ergonomic and safer when Blood exposes
metadata; explicit declarations remain necessary for opaque/native systems.
Parallel execution improves throughput but makes completion order unstable, so
observable effects require barriers, ordered reductions, or deterministic mode.

Still open: the exact built-in phase taxonomy; hybrid versus explicit access
declarations; worker-pool and data-parallel APIs; catch-up/drop/slowdown defaults;
snapshot versus shared-world extraction; deterministic guarantees; plugin package
and signing policy; hot-reload scope; and whether user modding is a product goal.
Blood evidence is still required for callback representation, module/ABI/FFI,
thread and memory rules, reflection/code generation, and safe unloading.

## Evidence and verification gaps

The design reuses established, inspectable patterns: Bevy's access-derived system
graphs, public system sets, and fixed-time schedule; Flecs staged pipelines;
Unity's explicit job dependencies and container safety; and fixed-step accumulator
and overload discussions in Gaffer on Games and Godot. These are precedents, not
selected dependencies. See the [scheduler research](../../research/subsystems/core/scheduler.md)
for primary links and tradeoffs, and [extension research](../../research/subsystems/core/extensions.md)
for lifecycle and trust-boundary evidence.

Candidate primary documentation (not freshly retrieved during this pass): [Bevy schedules](https://docs.rs/bevy/latest/bevy/ecs/schedule/index.html), [Flecs systems and pipelines](https://www.flecs.dev/flecs/md_docs_2Systems.html), [Unity job system](https://docs.unity3d.com/Manual/job-system.html), and [Bevy plugins](https://docs.rs/bevy/latest/bevy/app/trait.Plugin.html). Evaluate dependency DAGs and explicit serial execution alongside staged/data-parallel scheduling; no dependency is selected.

The [Blood setup check](../../research/blood-setup.md) leaves function
adapters, ABI, reflection, worker limits, hot reload and foreign-backend
packaging unverified. For [M2](../../../PROGRESS/milestones.md#dependency-dag)
start with a serial reference executor, a mock replaceable backend,
plugin failure and rollback, pause and overload. Repeat on a parallel
executor only for that claim, with its own B-04 evidence.
Use [Blood schedule exploration](../tooling/verification-design.md#choosing-a-test)
to challenge barrier ordering, cancellation and lost wakes. Save the
executed choices, enabled actors and conflicts. Drive the real executor
with the same workload and check the first semantic divergence under
`EXE-CONCUR-001`. A model-only result leaves B-04 open.
Check [client authority](scheduling.md#proposed-direction) separately
through the two CLIs at M3 and the editor at M6. Check integrated
headless replay at M5. Record target, backend/version, build flags, command
order and first divergence in every result.

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
