# Jolt and Rapier: rigid-body candidates

**Status:** research evidence, not a dependency decision. Both are viable candidates for Ichor's conventional rigid-body layer; neither alone defines the full physics scope (deformables, fluids, or tightly coupled multiphysics remain separate questions).

## Capability evidence

| Area | Jolt | Rapier | Evidence and boundary |
|---|---|---|---|
| 2D / 3D | 3D rigid-body engine. | Separate 2D and 3D engines; f32/f64 variants exist. | [Jolt overview](https://github.com/jrouwe/JoltPhysics); [Rapier crates](https://github.com/dimforge/rapier). Jolt is not a like-for-like 2D candidate. |
| Rigid bodies / contacts | Static, dynamic, kinematic bodies; broad shape support, CCD and multicore collision/solver pipeline. | Rigid bodies, colliders, CCD, SIMD-batched contact solver, optional whole-step parallelism. | [Jolt architecture](https://jrouwe.github.io/JoltPhysics/); [Rapier guide](https://rapier.rs/docs/user_guides/rust/). Exact shape edge cases need benchmark/testbed evaluation. |
| Constraints / joints | Fixed, distance, point, hinge, cone, slider, swing-twist, six-DOF, path, gear, rack-and-pinion, pulley, vehicle; motors for most. | Fixed, prismatic, revolute, spherical, plus generic joints; impulse and multibody joint representations. | [Jolt constraints](https://jrouwe.github.io/JoltPhysics/#constraints); [Rapier joints](https://rapier.rs/docs/user_guides/rust/joints/). Feature names do not establish equal stability or ergonomics. |
| Scene queries | Broadphase and narrowphase queries, ray/shape casts and collectors. Broadphase query ordering is explicitly not deterministic under multithreaded modification. | Query pipeline over world colliders: ray cast, shape cast, intersections, filters/predicates; based on broadphase BVH. | [Jolt architecture](https://jrouwe.github.io/JoltPhysics/); [Rapier scene queries](https://rapier.rs/docs/user_guides/rust/scene_queries/). |
| Character | Physical `Character` and query-driven `CharacterVirtual`; latter has move/slide, stairs, slopes, moving platforms, custom up axis. Virtual body has update-order artifacts and special collision/query handling. | General-purpose kinematic move-and-slide controller; supports slopes, stairs, obstacles, moving platforms. Docs say game-specific character behavior may need customization. | [Jolt character controllers](https://jrouwe.github.io/JoltPhysics/#character-controllers); [Rapier controllers](https://rapier.rs/docs/user_guides/rust/character_controller/). |
| Vehicle | `VehicleConstraint` supports virtual wheels or tracks; multiple vehicle implementations/sample coverage. | `DynamicRayCastVehicleController`: one chassis body; wheels are ray casts with spring suspension and friction, ported from Bullet's `btRaycastVehicle`. | [Jolt constraints](https://jrouwe.github.io/JoltPhysics/#constraints); [Rapier vehicle controller](https://rapier.rs/docs/user_guides/rust/vehicle_controller/). No documented guarantee of full physical wheel-wheel interactions in either abstraction. |
| Replay / determinism | Deterministic when mutation order and binary match. Cross-platform CMake option claims determinism across compilers, OSes and architectures (including ARM), with ~8% cost; caveats include nondeterministic broadphase query behavior. StateRecorder supports save/restore/check workflows. | Locally deterministic by default with same machine/version/compiler and identical construction/mutation order. `enhanced-determinism` supports cross-platform IEEE-754 targets; parallel results documented identical to sequential; incompatible with `simd8`. World snapshots can be restored. | [Jolt determinism](https://jrouwe.github.io/JoltPhysics/#deterministic-simulation); [Rapier determinism](https://rapier.rs/docs/user_guides/rust/determinism/), [Rapier snapshot API overview](https://github.com/dimforge/rapier/blob/master/src/lib.rs). Deterministic stepping is not itself a network protocol or proof of rollback correctness; game inputs, state mutation, IDs and serialization must also be deterministic. |
| Platforms / performance | C++ with multicore design; official repo includes platform build instructions and broad architecture support. Cross-platform deterministic mode names ARM and macOS. | Rust, C ABI and JS/WASM bindings; official browser support; optional parallel and SIMD. Repo specifically calls out Apple Silicon heterogeneous-core thread-pool tuning. | [Jolt repository](https://github.com/jrouwe/JoltPhysics); [Rapier repository/performance](https://github.com/dimforge/rapier). Apple Silicon support is supported by source/build ecosystem, but benchmark the exact native toolchain and target configuration. |
| License | MIT. | Apache-2.0. | [Jolt license](https://github.com/jrouwe/JoltPhysics/blob/master/LICENSE); [Rapier license](https://github.com/dimforge/rapier/blob/master/LICENSE). Verify notices and transitive dependencies during selection. |
| Blood integration | C++ API likely requires a C ABI or other FFI boundary unless Blood gains suitable C++ interop. | Rust API likely requires C ABI unless Blood can call Rust directly; C bindings are maintained. | Blood FFI, ABI stability, memory ownership, callbacks and build integration are unknown until Blood release. This is an integration risk, not an engine-scope limit. |

### Decision-relevant read

Rapier has the clearest documented path to one coherent 2D+3D rigid-body offering and built-in enhanced determinism, snapshots, C and WASM surfaces. Jolt presents a broader, mature 3D game-physics feature set (notably extensive constraint types and vehicle/character options) with multicore design and cross-platform deterministic mode. Jolt cannot cover 2D by itself; a mixed stack adds abstraction, tooling and replay consistency costs. No selection is recommended here because Blood interop and the planned benchmark are unresolved.

Neither should be presumed to cover all physics needs. Rapier has an experimental/developing soft-body area; Jolt documents XPBD soft bodies with explicit limits (e.g. no soft-soft collisions, no constraints operating on soft bodies). Compare them in the broader physics study as optional rigid/deformable components, not as evidence of full multiphysics.

## Fair standalone benchmark plan

Run the exact same engine-neutral scene definitions through thin adapters, preserving equivalent geometry, mass, material parameters and timestep. Publish adapter source, engine commit/version, build flags, compiler, OS, CPU/GPU, thread count, and raw per-frame data.

1. **Targets:** native Apple Silicon macOS arm64 and x86-64 Linux/Windows; run Rapier 2D+3D and Jolt 3D. Add WASM only as a separate portability case, not a direct native-speed comparison.
2. **Build profiles:** optimized release; single-threaded and configured parallel mode. For determinism, separately benchmark Rapier `enhanced-determinism` and Jolt `CROSS_PLATFORM_DETERMINISTIC`; record SIMD/numeric settings. Do not compare different precision or collision geometry silently.
3. **Scenes:** (a) 2D platformer collision/query scene (Rapier only); (b) 3D 1k/10k mixed primitive stack/drop scene; (c) 2k-body high-speed CCD scene; (d) 128-body articulated ragdoll and 1k-joint stress scene; (e) 4-wheel raycast vehicle and a separate constrained-wheel vehicle baseline; (f) character stair/slope/elevator traversal with scripted identical paths; (g) query-heavy scene with 10k rays and 1k shape casts/frame.
4. **Controls:** fixed 60 Hz simulation timestep; identical initial world and command stream; fixed seeds; warmup 300 steps, measure 3,600 steps, repeat 10 runs. Profile one and all physical cores. Keep rendering and game logic out of timed region; separately time adapter overhead.
5. **Metrics:** median/p95/p99 step time, throughput, peak memory, worker scaling, contact/joint count; penetration depth and drift; stack collapse count; CCD misses; character progress/errors; vehicle path/speed error; query result agreement; snapshot/save-restore cost and bytes.
6. **Repeatability:** run each command stream repeatedly on one machine and across target architectures. Hash canonicalized body transforms/velocities, contact events and query results each tick. Report first divergent tick and error magnitude, not only pass/fail. Exercise save/restore at fixed ticks, restore, replay inputs, and compare hashes. For Jolt, separately probe concurrent broadphase query ordering.
7. **Interpretation:** feature compatibility and stability gates precede speed ranking. A faster solver that fails the same scene's tolerance does not win. Do not treat rigid-body benchmarks as evidence for cloth, fluids, deformables or two-way coupling.

## Unknowns to resolve

- Which Blood ABI/FFI, native linking and callback patterns are possible and stable.
- Whether Ichor needs native cross-platform lockstep/rollback, server-authoritative correction, or only deterministic local replay; these have different requirements.
- Minimum release platforms and supported CPU architectures.
- Whether 2D and 3D must share one backend and common authoring/runtime API.
- Benchmark results on representative game scenes; upstream claims are not a substitute for this run.
- Required robustness/feature scope for soft bodies and how a separate solver would exchange contacts with rigid bodies.

## Primary sources

- [Jolt Physics repository and MIT license](https://github.com/jrouwe/JoltPhysics)
- [Jolt architecture and feature guide](https://jrouwe.github.io/JoltPhysics/)
- [Jolt determinism requirements](https://jrouwe.github.io/JoltPhysics/#deterministic-simulation)
- [Rapier repository, bindings and performance notes](https://github.com/dimforge/rapier)
- [Rapier user guide](https://rapier.rs/docs/user_guides/rust/)
- [Rapier joints](https://rapier.rs/docs/user_guides/rust/joints/)
- [Rapier scene queries](https://rapier.rs/docs/user_guides/rust/scene_queries/)
- [Rapier character controller](https://rapier.rs/docs/user_guides/rust/character_controller/)
- [Rapier vehicle controller](https://rapier.rs/docs/user_guides/rust/vehicle_controller/)
- [Rapier determinism](https://rapier.rs/docs/user_guides/rust/determinism/)


**Dimension-specific check.** Rapier documents ropes and volumetric bodies across dimensions and different constructors for grids, disks, and cloth. Qualify each binding and solver feature using the intended shape and dimension. [Rapier soft body constructors](https://rapier.rs/docs/user_guides/javascript/soft_body_creation_and_insertion/)
