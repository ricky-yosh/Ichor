# PhysX and Bullet

**Status: research only.** This comparison supports the broader [physics research](../../subsystems/simulation/physics.md). It does not select a dependency or constrain Ichor's full 2D/3D engine scope. Sources were reviewed on 2026-12-08; no backend was built, profiled, or independently benchmarked for this report.

## Summary

| | NVIDIA PhysX | Bullet Physics |
| --- | --- | --- |
| Current upstream evidence | NVIDIA release page lists PhysX SDK 5.9.1 (Oct. 2026); PhysX 5 is a mature multi-platform CPU/GPU SDK. [Releases](https://github.com/NVIDIA-Omniverse/PhysX/releases) · [SDK README](https://github.com/NVIDIA-Omniverse/PhysX/blob/main/physx/README.md) | Official C++ repository calls this Bullet Physics SDK; current upstream repository is active, but the release page still presents 2.85.1 as the latest tagged release. Treat the release/tag and master-branch distinction as a maintenance/integration question. [Repo](https://github.com/bulletphysics/bullet3) · [Releases](https://github.com/bulletphysics/bullet3/releases) |
| Core | 3D rigid bodies, articulations, contacts, joints, collision detection and queries; broad CPU feature set. | 3D rigid-body dynamics and collision detection, constraints, vehicles, character controller, soft bodies, and multibody APIs. |
| GPU | CUDA acceleration for selected rigid-body pipeline stages on Windows/Linux; GPU-only deformable feature families need CUDA. CPU remains the general portable path. | Mainline CPU path is portable C++; repository describes an experimental OpenCL GPGPU path, not a broadly qualified current production path. |
| 2D | No general-purpose 2D rigid-body subsystem is documented in the PhysX SDK. Pairing would require a separate backend or engine implementation. | No general-purpose 2D rigid-body subsystem in the main Bullet SDK. Pairing would require a separate backend or implementation. |
| License | Current SDK subtree carries Apache-2.0 and repository root carries BSD-3-Clause. [SDK license](https://github.com/NVIDIA-Omniverse/PhysX/blob/main/physx/LICENSE.md) · [Root license](https://github.com/NVIDIA-Omniverse/PhysX/blob/main/LICENSE.md) | zlib for most files, with exceptions for extras and bundled third-party libraries. [Bullet license](https://github.com/bulletphysics/bullet3/blob/master/LICENSE.txt) |
| Main uncertainty for Ichor | GPU feature/driver requirements, platform parity, Blood FFI and package burden; no backend selection before target matrix. | Current tagged release cadence versus active master, feature quality/maintenance per module, determinism contract, and package/API fit. |

PhysX is the stronger documented integrated CPU/GPU product if CUDA-class deployment is acceptable. Bullet is a permissive, C++03-compatible and broadly portable CPU library with a wide set of modules, but its GPU material is explicitly experimental. Neither supplies the complete 2D/3D physics scope by itself. These are tradeoffs to investigate, not decisions.

## PhysX evidence

### Capabilities and architecture

- PhysX SDK uses `PxScene` containing actors; rigid actors expose static/dynamic behavior, shapes, transforms, and constraints. It supports rigid bodies, joints and articulations. The default collision/dynamics pipeline is CPU, multithreaded and SIMD accelerated. [World and objects / SDK overview](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/)
- PhysX 5.4 documentation describes CPU and GPU versions of PGS and TGS solvers; TGS arrived in 5.1 and is recommended in the 5.4 docs. Solver type is a per-scene immutable-at-creation choice. [Rigid body dynamics](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/RigidBodyDynamics.html)
- Scene queries include raycasts, sweeps and overlaps with filtering. PhysX 5 offers a standalone lower-level query system over geometry/transforms, decoupled from actors. GPU broadphase does not serve scene queries: query processing remains CPU-side. [Scene queries](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/SceneQueries.html)
- Character controllers and vehicle modules are available; GPU rigid bodies can be used with both. The current vehicle docs show modular vehicle components operating on the rigid body in a PhysX scene. [Vehicles](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/Vehicles.html) · [GPU rigid bodies](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/GPURigidBodies.html)
- PhysX 5 includes PBD particle systems and cloth/inflatable/liquid capabilities, plus FEM soft bodies. The 5.4 soft-body docs explicitly state soft bodies are GPU-only and CUDA-dependent. These specialized capabilities should not be conflated with broad rigid-body portability. [SDK overview](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/) · [Soft bodies](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/SoftBodies.html)
- Repository GPU documentation states CUDA GPU rigid-body acceleration requires Windows or Linux and CUDA-capable hardware; GPU acceleration covers broad phase (optional), contact generation, shape/body management and constraint solving, while all other features run on CPU. GPU rigid actors use the ordinary API. Caveats include supported contact pairs, GPU cooking data for meshes, contact modification falling back to CPU, and CPU work for non-D6 joint shaders. [GPU rigid bodies](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/GPURigidBodies.html)

### Determinism, portability and licensing

- PhysX 5.4 claims repeatability for rigid bodies and articulations on a specific platform/build if a fresh scene is recreated with the same API-call order, fixed stepping and same callback effects. It does not promise cross-platform bitwise identity; compiler, architecture and floating-point differences can diverge. Non-rigid actors such as PBD particles and soft bodies are explicitly outside the guarantee. Enhanced determinism can reduce divergence from adding noninteracting actors, at a performance cost, but is unsupported on GPU. This is a scoped same-build contract, not a whole-game replay/network guarantee. [API basics: determinism](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/API.html)
- The CPU SDK is described as multiplatform; current documentation emphasizes Windows/Linux for CUDA acceleration. PhysX CPU support on Apple platforms must be checked against the exact SDK release/build system. Do not infer Apple Silicon support or parity from general “multi-platform” wording. [SDK README](https://github.com/NVIDIA-Omniverse/PhysX/blob/main/physx/README.md)
- Pin the SDK release and review the source, optional GPU artifacts, and extras separately. The current SDK subtree already contains the Apache-2.0 license. [SDK license](https://github.com/NVIDIA-Omniverse/PhysX/blob/main/physx/LICENSE.md)

### Performance evidence and limits

PhysX docs explain which stages can run on CUDA but supply no hardware-neutral speedup claim that can be carried over to Ichor. The documentation says gains scale with arithmetic complexity and names GPU pipeline caveats; host/device transfers, scene size, contact topology, unsupported pairs and CPU-only queries can dominate. NVIDIA-hosted benchmark evidence would need to be re-run on Ichor's representative workloads and supported devices. [GPU rigid bodies](https://nvidia-omniverse.github.io/PhysX/physx/5.4.0/docs/GPURigidBodies.html)

## Bullet evidence

### Capabilities and architecture

- Bullet is a C++ SDK for real-time collision and multi-physics. The upstream repository lists C++03 compiler requirements and says tested platforms include Windows, Linux, Mac OS X, iOS and Android. This is not a claim of current CI coverage or Apple Silicon feature/performance parity. [Official repository](https://github.com/bulletphysics/bullet3)
- Its mainline modules include 3D collision detection and rigid-body dynamics; source includes rigid-body constraints, a raycast vehicle, soft-body collision/interactions, and multibody mechanisms. The example browser includes volume soft bodies and vehicle scenes. This confirms code/examples exist; it does not establish production quality for every workload. [Repo](https://github.com/bulletphysics/bullet3) · [vehicle code](https://github.com/bulletphysics/bullet3/blob/master/src/BulletDynamics/Vehicle/btRaycastVehicle.h) · [soft-body code](https://github.com/bulletphysics/bullet3/blob/master/src/BulletSoftBody/btSoftBody.h) · [example list](https://github.com/bulletphysics/bullet3/blob/master/examples/ExampleBrowser/ExampleEntries.cpp)
- The core API is a native C++ API, with PyBullet for Python-oriented robotics/RL/VR usage. The official README recommends PyBullet in those domains, but that binding does not itself provide a stable engine-facing C ABI for Blood. [Official repository](https://github.com/bulletphysics/bullet3)
- The upstream README describes optional OpenCL GPGPU support for collision detection and rigid-body dynamics, previously tested on Windows, Linux and Mac OS X. It also warns of driver kernel-compilation failures, incomplete kernel test coverage, and no OpenCL CPU-device support. This is experimental support described by upstream, not a modern cross-vendor GPU guarantee; the docs do not establish current Apple Silicon/OpenCL compatibility. [Official repository, GPGPU requirements](https://github.com/bulletphysics/bullet3)
- Bullet soft-body APIs include node/face/tetra structures and rigid/deformable contact representation. This indicates deformable capability, not fluid simulation or robust two-way multiphysics in all scenes. The README's broad “multi-physics” description should not be read as a feature parity matrix. [Soft-body header](https://github.com/bulletphysics/bullet3/blob/master/src/BulletSoftBody/btSoftBody.h)

### Determinism, portability and licensing

- The official Bullet sources reviewed here do not state a supported deterministic replay contract comparable to PhysX's documented conditions. Third-party discussions raise the question but are not normative evidence. For Ichor, treat determinism as unknown until a pinned build is tested: repeat fixed-step command streams, vary actor creation order, compiler, SIMD options and architecture; measure first divergence and document limits. [Repository](https://github.com/bulletphysics/bullet3)
- Upstream says C++03 is sufficient and lists Mac OS X among tested platform families; it does not explicitly name Apple Silicon. Confirm modern Apple toolchains, ARM64 SIMD paths, package behavior and actual performance. Legacy platform names are not enough to establish present-day support. [Official repository](https://github.com/bulletphysics/bullet3)
- Most source is zlib licensed, permissive for commercial use, but `Extras` and `examples/ThirdPartyLibs` are exceptions. Review the precise files included in a product and their notices. [LICENSE.txt](https://github.com/bulletphysics/bullet3/blob/master/LICENSE.txt)

### Performance evidence and limits

The upstream README says the experimental OpenCL route can execute collision and rigid-body dynamics on GPU, but also reports kernel compilation and coverage caveats. It gives hardware examples from the 2012-era AMD Radeon 7970 / NVIDIA GTX 680 generation, not a current comparative benchmark. No cross-engine benchmark or current Apple Silicon measurement follows from those claims. Benchmark Bullet's supported CPU path independently from its optional OpenCL path and compare only after matching solver settings and quality thresholds. [Official repository](https://github.com/bulletphysics/bullet3)

## Relevance to Ichor and evaluation

- Both are 3D-oriented candidates; neither closes the full general 2D/3D requirement. The engine should preserve a backend-neutral physics contract while independently evaluating 2D and 3D implementations.
- PhysX offers richer integrated GPU and deformable paths, but ties GPU features to CUDA-capable platforms and has explicit determinism limits. Bullet offers broad CPU portability and source availability, but GPU support is experimental and the release/package story needs closer audit.
- Do not assume either handles all 2D/3D rigid bodies, character movement, vehicles, cloth, fluids, queries and replay with one shared quality/performance profile. Evaluate rigid bodies, controllers, vehicles, deformables and fluids as distinct capability areas.
- Keep operations internal to the engine runtime; agent-facing APIs should expose typed create/configure/inspect/query/snapshot/replay operations, not remote per-body solver loops. Both libraries expose enough structured runtime concepts to inform adapters, but integration should publish Ichor's stable contract rather than leak library object IDs and callback lifetimes.
- Before dependency choice, establish the target platform matrix, required 2D/3D semantics, same-build and cross-platform replay requirements, Blood ABI and threading constraints, package/distribution rules, GPU tier, and licensing policy.

### Fair standalone benchmark plan

Use one versioned fixture set and adapter contract for each candidate. Record exact commit/tag, compiler and flags, CPU/GPU/driver/OS, timestep, substeps, solver mode/iterations, broadphase, shape cooking flags, seed, insertion order, warm-up policy and raw per-tick results. Compare equivalent features only; mark unsupported combinations instead of silently substituting behavior.

1. **Rigid-body correctness:** stacks, mixed convex/mesh contacts, friction/restitution, joints/articulations, sensors, CCD, sleep/wake, filtering, ray/sweep/overlap queries, multiple worlds, and add/remove churn. Record penetration/error, stack drift, missed collisions and event ordering.
2. **Controller and vehicle behavior:** stair/slope/edge traversal, moving platforms, high-speed motion, wheel/road query cost and stability. Measure results against an engine-level expected behavior envelope, not only backend FPS.
3. **Deformables and fluids:** separate tests for cloth, volumetric soft body, particles/fluid and rigid coupling. Match mesh/particle resolution and error bounds; report whether two-way coupling is supported in that exact path. PhysX PBD/FEM and Bullet soft body are not equivalent workloads by name alone.
4. **Repeatability:** run the same fixed-step recording 100 times per exact build; hash canonicalized state each tick and report the first divergence. Then vary worker counts, actor insertion/removal, compiler/optimization and platform. Report same-build determinism separately from cross-platform determinism and from GPU/non-rigid paths.
5. **Performance and deployment:** clean and warm startup, median/P95/P99 step time, memory, worker utilization, CPU↔GPU transfer time, query latency, and device loss/fallback. Include supported Apple Silicon and non-CUDA devices in the matrix. No source documentation benchmark substitutes for these matched measurements.

## Blood-dependent questions

Defer ABI and backend packaging decisions until Blood's release clarifies C interop, callbacks, ownership/lifetimes, threading, atomics/SIMD, platform targets, GPU interop and distribution. The engine-level physics interface, fixed-step boundary, stable identity mapping, replay goals, headless test format, and agent inspection/control contract can be designed before those answers arrive.
