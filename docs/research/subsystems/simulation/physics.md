# Physics research

**Recommendation for review.** Evaluate rigid-body backends and deformable solvers on overlapping workloads. Measure contact quality and repeatability alongside frame time.

This document records evidence and evaluation criteria for [Ichor's physics architecture](../../../architecture/simulation/physics.md). It compares prior art; it does not approve dependencies or reduce the engine's general 2D/3D scope.

[Deep physics comparison and independent review](../../physics/README.md)

## Candidate evidence

| Candidate | Evidence in primary sources | What remains unproven for Ichor |
| --- | --- | --- |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics) | MIT C++ rigid-body/collision library with public source, docs, samples, tests, performance harness and viewer. Official [architecture docs](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/Architecture.md) describe body IDs and locking/nonlocking access. They warn that bodies/constraints cannot be read or written while `PhysicsSystem::Update` runs; collision and activation callbacks may run on multiple threads. Official [determinism docs](https://jrouwe.github.io/JoltPhysicsDocs/5.2.0/#deterministic-simulation) state that simulation is deterministic when mutation APIs are called in the same order using the same binary. Cross-platform mode has been tested for specified compiler/OS/architecture combinations and the docs report an approximately 8% cost. The official [performance test guide](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/PerformanceTest.md) includes repeat runs, per-frame CSV, state recording/validation, and hash validation. | 3D rigid bodies are its focus; Ichor still needs a separate 2D path. Determinism covers the backend under stated conditions, not gameplay, ECS ordering, input, callbacks, or networking automatically. Validate target builds, Blood interop and package strategy, synchronization fit, and performance on chosen devices. |
| [Rapier](https://rapier.rs/docs/) | Apache-2.0 Rust 2D and 3D engines. Official docs list rigid bodies, joints, soft bodies (rope/cloth/deformable solids), contact events, sensors, snapshots, optional cross-platform determinism, and Rust/C/JavaScript/Python APIs. | Confirm exact guarantee boundaries for determinism, backend maturity/features by dimension, target performance, bindings and Blood interop. Independent 2D and 3D crates may mean different semantics and operational costs. |
| [Box2D 3](https://box2d.org/documentation/) | MIT, portable C17 2D rigid-body engine. Official docs cover multiple independent worlds, joints/motors/springs, CCD/speculative contacts, sensor/contact/body movement events, overlap/cast queries and a dynamic tree. They specify MKS tuning and explain precision limits for large worlds. Repository provides samples, tests, benchmarks and recording support. | It is 2D only; pairing with a separate 3D backend means Ichor must define consistent user-facing semantics. Evaluate the current C API against Blood's eventual native ABI and target matrix. |
| [NeDO](https://zhoujingyu.com/nedo/) | The December 2026 paper describes a learned iterative optimizer for implicit-Euler deformable simulation on irregular triangle/tetrahedral meshes. The authors report cloth self/inter-object contact handling by interleaving truncation with iterations; the paper includes comparisons, performance data and explicit failure cases. The [author repository](https://github.com/zhojyu/nedo) documents Linux with NVIDIA GPU/CUDA 12 and now provides training instructions, data preparation, and trained weights. | This is specialized 3D deformable simulation, not a general rigid-body engine or 2D backend. Paper results apply to reported setups. It reports that iteration budget affects cost and robustness; Figure 21 reports a NaN at 11.63 seconds with five iterations, while the 20-iteration run completes. [NeDO paper](https://zhoujingyu.com/nedo.pdf) Audit source/checkpoint provenance and reproduce behavior before considering use. It is research evidence, not production evidence. |
| [tinyNeDO](https://github.com/wrong-nebula/tinyNeDO) | A distinct recent project advertises WebGPU neural deformable simulation, cloth/soft-body demonstrations, multiple integrations, source/shaders, weights, example scenes, browser demo and benchmark JSON. These artifacts support that a demonstrator/codebase exists. | README performance, correctness, cross-platform portability, two-way coupling and integration statements are author claims, not independently validated results. It is a deformables-focused project, not a full 2D/3D rigid-body backend. Verify lineage to NeDO, benchmark method/hardware, contact correctness, reproducibility, browser/device coverage, maintenance, and provenance of weights/assets. An Apache-2.0 repository license does not on its own establish provenance/licensing of every included model or asset. |

The established CPU-oriented options (Jolt, Rapier, Box2D) and emerging GPU deformable options (NeDO/tinyNeDO) solve different problems. A backend ecosystem may be more appropriate than forcing a single solver to handle rigid bodies, characters, cloth, hair, fluids, and deformable solids. That approach creates integration work around world boundaries, interaction, IDs, serialization, determinism, debugging, and asset conversion.

## Techniques to carry into architecture

- **Determinism and replay:** fixed stepping, ordered commands, stable body mapping, canonical snapshots and hashes. Distinguish backend repeatability on one binary from cross-platform determinism and whole-game/network determinism.
- **Parallel access and streaming:** background collider cooking and world streaming can avoid frame stalls. Define when mutations become visible, how queries observe concurrent updates, and callback threading. Jolt documents explicit synchronization restrictions that should inform the contract.
- **Specialized solvers:** rigid bodies, character controllers, cloth, hair, volumetric deformables, particles and fluids have different requirements. Keep specialized capabilities composable and observable.
- **Data-oriented scheduling:** synchronize ECS intent to backend state at explicit phases; let the backend step hot data internally. Never model engine stepping as repeated remote tool calls.
- **Agent-facing observability:** expose schema-described create/configure/inspect/query/snapshot/replay operations and headless scenarios. Development-only commands can expose contact traces, solver counters, broadphase/debug views and deterministic replay. GUI, CLI and JSON-RPC must observe the same authoritative state.

## Reproducible evaluation plan

Before selecting a backend, create an engine-level conformance suite. Store scenario inputs and expected behavior in versioned fixtures; record backend/version/build flags, target device, timestep, substeps, seeds, and command order with every result. Run each test in a clean process and report raw per-tick timings and memory, not only an average FPS.

1. **Behavioral conformance:** falling/resting body, rotated box, compound shape, joint/motor/spring, sensor begin/end, contact begin/end, filtering, ray/overlap/shape cast, CCD tunneling case, sleeping/wake, body destruction/recreation and multiple worlds.
2. **Stress and scale:** dense stacks, many sleeping bodies plus moving actors, high-speed bodies, broadphase churn from scene streaming, large static geometry, high query concurrency, and many worlds. Record P50/P95/P99 tick time, peak memory, body/contact counts and missed frame budget.
3. **Determinism:** repeat identical command/input recordings at least 100 times on the same build; hash canonicalized state each tick. Repeat cross compiler/OS/CPU architecture only where the backend claims support. Compare first divergence tick and state diff, not just final positions.
4. **Save/replay:** capture at fixed ticks, restore, continue, and compare per-tick state/events. Test both engine-authored portable state and backend-native snapshots; document version incompatibility if present.
5. **Agent workflow:** run headless via CLI/RPC with no GUI, query structured body/contact state, reproduce a failure by run ID, pause/step, inspect debug counters, mutate at a safe phase, and export a replay bundle. Ensure batch operations are practical and the runtime retains full internal throughput.
6. **Deformables (separate suite):** fixed mesh and motion fixtures for cloth self-contact, cloth-body contact, stiffness/mass ratios, high deformation and volumetric solids. Record intersection/penetration statistics, energy/residual convergence, visual artifacts, GPU/CPU memory, device and warm/cold frame times. For learned solvers, record checkpoint hash and inference settings, and retain a conventional solver baseline.

Run the suite across the actual supported hardware/platform matrix once Blood defines it. Track correctness, performance and portability separately; a fast result on one GPU does not establish a portable default.

## Recommendations (not approved decisions)

- Define Ichor service semantics, stable identity mapping, synchronization phases, snapshot/replay contract, and conformance tests before choosing a backend.
- Evaluate 2D and 3D independently, including the cost of keeping their behavior consistent.
- Prefer established reusable collision and constraint solvers over defaulting to a custom general solver.
- Treat NeDO as a research lead for deformables and tinyNeDO as an unverified demo pending independent reproduction; neither is evidence to replace rigid-body simulation.

## Blood-dependent questions

Defer dependency choice until Blood establishes compiler targets, numeric types, native ABI/FFI, threading/memory model, SIMD and GPU support, package/distribution rules, and profiling/debug integration. Engine-level decisions that do not require Blood include public physics semantics, world/entity ownership, fixed-step boundary, transform authority, replay/snapshot requirements, headless scenario format, and agent-facing inspection/control contracts.
