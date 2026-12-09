# Prioritized architecture decision queue

**Review agenda, not approvals.** The [accepted decisions](../decisions-made/README.md) remain authoritative. See the [audit verdict](audit-verdict.md) and [contract audit](contract-audit.md) for open tradeoffs and fixture prerequisites. Review recommendations individually and record the chosen alternative and rationale there; don't select libraries, storage formats, transport, or ABI by implication.

| Priority | Decision and proposed starting point | Evidence/exit condition |
| --- | --- | --- |
| P0.1 | [Identity and ECS](runtime/ecs-design.md): distinguish authored, asset, instance and live identity; specify storage-independent lifetimes | [`ECS-*`](runtime/ecs-design.md#testable-contracts): rename, duplicate, nested instantiation, delete/recreate and restart traces; approve [identity question](../open-questions/scope/object-identity.md) |
| P0.2 | [Execution and composition](runtime/execution-design.md): establish owners, tick phases, barriers, plugin dependency and adapter contracts | [`EXE-*`](runtime/execution-design.md#contract-index): trace conflicting jobs, pause/step, initialization failure and teardown against both reference genres |
| P0.3 | [Shared authoring](tooling/session-design.md) and [Agent/Debug CLI](tooling/agent-interface.md): define revision, transactions, discovery, subscriptions, retry and undo semantics | [`SES-DISC-001`, `SES-CONFLICT-005`, `SES-RETRY-006`, `SES-RESUME-007`, `SES-UNDO-009`, `SES-CONVERGE-012`](tooling/session-design.md#testable-contract-ids): two clients concurrently edit an object, lose a reply, reconnect, and converge without duplicate mutation |
| P0.4 | [Content](delivery/content-design.md): schema ownership, persisted identity, import/cook, migration and reload boundaries | [`CONTENT-*`](delivery/content-design.md#agent-test-ids): trace rename/reimport, unknown component, old scene, failed reload and [pinned/stale export](delivery/distribution.md) |
| P1.1 | [Verification](tooling/verification-design.md): choose replay scope, checkpoints, visual comparison and debug provenance | [`VER-REPLAY-001/002`, `VER-VIS-001/002`, `VER-ART-001`](tooling/verification-design.md#testable-contract-ids): headless replay and offscreen capture of the same fixture; report first divergent tick and capture tolerance |
| P1.2 | [Rendering](presentation/rendering-design.md): define shader interface, graph boundary, frame history and capability tiers | [`RENDER-*`](presentation/rendering-design.md#testable-contracts): 2D/3D frame traces, resize/camera cut/reset, fallback and validation matrix |
| P1.3 | [Target qualification](delivery/qualification-design.md) and [performance budgets](performance-design.md): select first target and workload envelope | [`QUAL-01`–`QUAL-09`](delivery/qualification-design.md#future-contract-tests) plus [`PERF-01`–`PERF-06`](performance-design.md#future-contract-tests); recorded minimum device, settings and metrics; qualified build/run/package path |
| P2 | Integrate each existing [subsystem](README.md) through its service/adapter contract; preserve [physics portability](../decisions-made/physics-backends.md) | [PHYS and cross-service tests](simulation/physics.md) · [service contracts](service-contracts.md); compare candidates with the same fixtures, explicit required/optional features and measured costs. Required unsupported cells preclude a general-purpose winner; approve coverage/quality gates before scoring. |

**Parallel evidence lane:** [Blood probes](../research/blood.md) B-01 through B-08. Approving conceptual semantics doesn't prove Blood implementation feasibility. Once a compiler exists, gather evidence for ownership, concurrency, ABI, schema registration, modules and devices before committing implementation architecture. Platform/device and workload selection can proceed alongside P0 reviews; it gates actual performance claims.

## End-to-end acceptance fixtures

These are proposed design traces, not implementation work or a change to the approved game scope.

- **Shared animated door:** GUI renames the authored object; CLI edits a material; undo detects a conflicting edit; instantiate twice; pause and step an animation; capture; save/reload; reimport a mesh; export with content pinned.
- **2D crowded room:** move multiple actors, add/remove components, issue queries across structural changes, replay recorded input headlessly, then compare a rendered frame at a known tick.
- **3D animated environment:** stream assets, update camera and poses, use fixed-step physics, supply motion vectors and history resets; compare adapter capabilities and quality tiers without claiming numerical equivalence.
- **Extension failure:** register a component and operation, reject a missing required capability, unwind partial initialization, migrate its data and verify removal leaves no dangling resource/command.

Each trace records project revision, world and session IDs, selected profiles, schema/content versions, adapter versions and outcomes as appropriate. Link individual contract IDs from the relevant design deep dives. Contract tests are future executable acceptance criteria, not tests passing today.
