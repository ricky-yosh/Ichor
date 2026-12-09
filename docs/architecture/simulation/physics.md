# Physics

[Physics backend boundary and compatibility guarantees](../../decisions-made/physics-backends.md) · [Compare the full physics architecture options and benchmark plan](../../research/physics/README.md)

## Capability map

Ichor is a general-purpose 2D/3D engine, so both dimensions remain first-class scope. The physics service should cover independent worlds, fixed-step simulation, static/dynamic/kinematic bodies, collider shapes and compounds, joints, collision layers, sensor/contact events, ray/shape queries, character controllers, sleeping, CCD, determinism controls, and runtime debug visualization. Physics is optional and replaceable; the engine owns world/body identity, scheduling boundaries, event/query semantics, serialization boundaries, backend adapters, and asset-to-collider workflows. Backends own hot simulation data and collision/constraint solving.

Define one transform authority and phase for each body: authored/game transforms enter before a physics tick; simulated poses return after it; rendering interpolates physics snapshots. Keep per-body iteration and stepping internal to the runtime; tools operate through batched, typed commands at synchronization boundaries.

## Dependencies

Decisions depend on world identity/lifetime, math and unit conventions, fixed-step scheduling and concurrency, transform/presentation rules, persistence/replay, and Blood's eventual ABI/platform/build support. See [the detailed research and evaluation plan](../../research/subsystems/simulation/physics.md).

## Recommendations (not approved decisions)

- Define Ichor's public physics service contract and headless replay/testing surface before selecting dependencies.
- Evaluate 2D and 3D backends independently; do not require one solver to cover rigid bodies and every deformable/particle workload.
- Prefer mature reusable collision/constraint implementations over writing a general solver from scratch. Treat specialized deformable solvers as separate capabilities.
- Keep backend selection open until Blood's compiler targets, FFI/ABI, threading, numeric/SIMD/GPU support, and packaging constraints are known.

## Open decisions

- Can a project host multiple isolated worlds, and can worlds stream or migrate without invalidating stable game-facing IDs?
- What determinism guarantees are required: repeatable same-build runs, cross-platform runs, or network lockstep?
- Can multiple backends or specialized solvers coexist in one project? How do they exchange contacts and state?
- How do transforms, scale, parented bodies, character controllers, animation, and physics interact?
- Which snapshots are portable saves, and which are backend/version-specific replay artifacts?
- How can users add backends without putting per-tick operations across the eventual Blood interop boundary?

## Blood gates

Defer backend selection until Blood establishes compiler targets, numeric representation, native ABI/FFI, threading and memory model, SIMD/GPU support, distribution constraints, and profiling/debug integration. Define engine-level semantics, synchronization, replay format, and agent inspection/control surfaces before then; implementation milestones do not narrow the 2D/3D product scope.
