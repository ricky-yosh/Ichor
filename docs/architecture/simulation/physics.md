# Physics

[Physics backend boundary and compatibility guarantees](../../decisions-made/physics-backends.md) · [Compare the full physics architecture options and benchmark plan](../../research/physics/README.md)

The [destruction proposal](destruction/README.md) applies these boundaries
to changing compounds, support loss and persistent collision.

## Capability map

Ichor is a general-purpose 2D/3D engine, so both dimensions remain first-class scope. The physics service should cover independent worlds, fixed-step simulation, static/dynamic/kinematic bodies, collider shapes and compounds, joints, collision layers, sensor/contact events, ray/shape queries, character controllers, sleeping, CCD, determinism controls, and runtime debug visualization. Physics is optional and replaceable; the engine owns world/body identity, scheduling boundaries, event/query semantics, serialization boundaries, backend adapters, and asset-to-collider workflows. Backends own hot simulation data and collision/constraint solving.

Define one transform authority and phase for each body: authored/game transforms enter before a physics tick; simulated poses return after it; rendering interpolates physics snapshots. Each presentation snapshot carries the source tick pair, interpolation factor, and a discontinuity reason when interpolation must reset (teleport, correction/rewind, spawn/despawn, scene load, or missing history). The runtime defines hold/reset behavior for the first sample, a paused world, catch-up ticks, and an unavailable endpoint; it does not leave extrapolation implicit. Keep per-body iteration and stepping internal to the runtime; tools operate through batched, typed commands at synchronization boundaries.

## Character Control

Game code supplies intent. The controller proposes movement or drive
targets. The adapter resolves collisions, contacts and constraints.
[Animation and physics](../service-contracts.md) hand off one pose writer
per phase. Preserve separate [native 2D movement trials](../../research/physics/evaluation/stages.md).

The [four-way 3D trial](../../research/physics/locomotion/README.md)
compares clips and IK, powered rules, learned balance corrections on
authored motion and fully learned joint control. Both learned paths are
optional research. Neither is an engine dependency or shipping default.
Only after [qualification](../../research/physics/locomotion/checks.md)
could a game select one per character with an explicit fallback policy.
Visual presets cannot select or replace an authoritative controller.

## Fixture-profile contracts

These IDs define falsifiable adapter behavior without selecting a global unit
system, numeric precision, or tolerance. Every fixture supplies a profile that
names its dimension, coordinate/unit convention, numeric representation,
time-step policy, comparison tolerances, event-order policy, and required
capabilities. Results record the profile and backend/version.

For the [agreed portability test](../../decisions-made/physics-backends.md),
pin the portable game source digest and scene for each dimension. Change
adapter configuration, rebuild or restart and load a fresh world. Run the
same filter, handle and contact checks. A required game code edit fails
the portability claim for that profile. Keep [versioned extensions](../runtime/execution-design.md#contract-index)
explicit. Report every adapter, including unmet requirements. One adapter
cannot establish [portability](../delivery/qualification-design.md#future-contract-tests).

| ID | Contract | Minimum assertion |
| --- | --- | --- |
| `PHYS-CAP-001` | Capability negotiation | Reject an unmet required capability or fixture field before tick 0. Name the requirement, profile and adapter in the CLI at M5 and compare the same diagnostic in the editor at M6. Allow only project-declared optional fallbacks. For a portability claim repeat the [adapter comparison](#fixture-profile-contracts) under `QUAL-03`. |
| `PHYS-OBS-001` | Observation and filtering | Put two separated bodies on one ray, excluding only the nearer body by layer. Require the farther body's Ichor handle, then include both and require the nearer one for the closest hit. Record the published tick and phase. A safe-point change cannot affect an earlier query. Contact and sensor events identify their visibility tick. |
| `PHYS-HANDLE-001` | Handle lifetime | A destroyed or world-mismatched body handle is rejected with a typed error and cannot alias a later body. |
| `PHYS-EVENT-001` | Contact event semantics | Given a fixture profile's contact ordering and tolerance policy, each adapter matches the fixture’s predeclared begin/stay/end oracle (for invariant cases); trajectory-dependent membership is compared only under the declared profile/tolerance, not assumed identical across solvers; unspecified ordering is reported as unordered rather than compared accidentally. |
| `PHYS-TRANSFORM-001` | Transform handoff | Authored transforms are consumed only at the declared pre-tick phase and simulated poses are published only at the declared post-tick phase on success. Check [the paused pose](../tooling/agent-contract-map.md#control-fixtures-by-profile) against the last simulated pose. Preserve interpolation metadata and discontinuity reasons for rendering. |
| `PHYS-SNAPSHOT-001` | Snapshot classification | Portable engine snapshots, pinned-runtime snapshots, and backend-native snapshots declare their class and reject restore when profile, schema, capability, or backend/version requirements are absent. |

## Dependencies

Decisions depend on world identity/lifetime, math and unit conventions, fixed-step scheduling and concurrency, transform/presentation rules, persistence/replay, and Blood's eventual ABI/platform/build support. See [the detailed research and evaluation plan](../../research/subsystems/simulation/physics.md).

## Recommendations (not approved decisions)

Compare [individual solver stages](../../research/physics/evaluation/stages.md)
separately from the portable adapter checks. Benchmark results cannot
qualify a backend on an untested dimension or coupling mode.

- Define Ichor's public physics service contract and headless replay/testing surface before selecting dependencies.
- Evaluate 2D and 3D backends independently; do not require one solver to cover rigid bodies and every deformable/particle workload.
- Prefer mature reusable collision/constraint implementations over writing a general solver from scratch. Treat specialized deformable solvers as separate capabilities.
- Keep backend selection open until Blood's compiler targets, FFI/ABI, threading, numeric/SIMD/GPU support, and packaging constraints are known.

## Open decisions

- Can a project host multiple isolated worlds, and can worlds stream or migrate without invalidating stable game-facing IDs?
- What determinism guarantees are required: repeatable same-build runs, cross-platform runs, or network lockstep?
- Can multiple backends or specialized solvers coexist in one project? How do they exchange contacts and state?
- How do transforms, scale, parented bodies, character controllers, animation, and physics interact? Fixture profiles must make any chosen convention explicit before comparison.
- Which snapshots are portable saves, and which are backend/version-specific replay artifacts?
- How can users add backends without putting per-tick operations across the eventual Blood interop boundary?

## Blood gates

Defer backend selection until Blood establishes compiler targets, numeric representation, native ABI/FFI, threading and memory model, SIMD/GPU support, distribution constraints, and profiling/debug integration. Define engine-level semantics, synchronization, replay format, and agent inspection/control surfaces before then; implementation milestones do not narrow the 2D/3D product scope.
