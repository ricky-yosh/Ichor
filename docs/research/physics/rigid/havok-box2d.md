# Havok, Box2D, and Chipmunk2D

This comparison is evidence for Ichor's physics architecture, not a dependency decision. Ichor's goal remains a general-purpose 2D/3D engine. These products occupy different parts of that space: Havok is a proprietary, integration-heavy 3D middleware suite; Box2D and Chipmunk2D are source-available 2D rigid-body libraries.

## At a glance

| | Havok Physics SDK | Box2D | Chipmunk2D |
|---|---|---|---|
| Intended role | Commercial C++ middleware integrated into a proprietary engine; 3D rigid bodies, constraints, queries, characters, particles | General-purpose 2D game rigid-body simulation | Lightweight 2D rigid-body simulation |
| 2D/3D | 3D product; no first-party 2D rigid-body product is documented | 2D only | 2D only |
| Source and terms | Proprietary commercial licensing; pricing and platform scope depend on project and selected products | MIT; C17 source | MIT; C source |
| Public evidence on target platforms | Havok advertises leading game-platform support, but detailed SDK support matrix is provided during evaluation | Portable C17; v3.1 release notes report macOS/Windows sample CI and Apple Silicon Neon path | Project documents Mac OS X/Xcode support and ARM Neon optimization; current per-platform support matrix is not published in the README |
| Determinism | Havok advertises cross-platform determinism; SDK-specific configuration and guarantees require vendor evaluation | v3.1+ explicitly documents algorithmic, multithreaded, and cross-platform determinism; snapshots/replay are experimental and build-sensitive | No comparable first-party cross-platform determinism promise found in project documentation |

## Havok: what the product is

Havok Physics is a C++ SDK intended for integration into a proprietary game engine. Its public product sheet names rigid-body simulation, constraints, and queries, and the current product page also lists dynamic bodies, large-world support, particles, geometry processing, ragdolls, shape types, character controllers, visual debugging, and cross-platform determinism. These are vendor-described capabilities, not independent comparative benchmark results. Havok Physics, Havok Cloth, Navigation, and other products are separately licensed; do not assume a Physics license supplies deformables or navigation.

The commercial SDK and the Unity package are distinct acquisition paths. Havok's site says SDK terms and pricing depend on project, platforms, and selected products, and asks teams to contact Havok for an evaluation. The Unity package documentation describes a binary-only distribution of the 2021.2 SDK, with no C++ source access or direct Havok developer support under that package; separate SDK licensees have different rights. Historical Unity package pricing/entitlement text is version-specific and must not be treated as today's quote or as terms for a standalone Blood engine.

**Implication for Ichor:** Havok is a possible 3D backend to evaluate if commercial terms, platform coverage, integration access, and support fit. Public materials do not settle those questions. It does not replace the need for a 2D physics path, nor establish an appropriate 2D/3D common abstraction. No independently reproducible public benchmark located here supports the vendor's “fastest” claim.

## Box2D: 2D scope and demonstrated facilities

The current Box2D project describes a 2D engine with convex polygons, capsules, circles, rounded polygons, segments/chains, multiple shapes per body, filters, sensors, ray/shape/overlap queries, continuous collision, contacts, and revolute/prismatic/distance/motor/weld/wheel joints. It also exposes a geometric character mover and a dynamic mover. It is not a 3D solver and does not claim to provide general cloth, soft-body, or fluid simulation.

The upstream release history currently includes Box2D 3.2 (October 2026). Box2D v3 is C17 and data-oriented, with SIMD and multithreaded execution. The 3.1 release notes document custom SSE2 and ARM Neon paths, including Apple Silicon gains; 3.2 adds large-world support and recording/replay work. This is meaningful portability evidence, but Ichor should still build and measure its intended targets; a project's sample CI and CPU dispatch do not prove every compiler/OS/ABI combination.

### Determinism and replay

Box2D's determinism write-up distinguishes algorithmic determinism, determinism across worker counts, and cross-platform determinism (introduced in 3.1). The FAQ says 2-thread and 8-thread runs reproduce each other and cross-platform determinism assumes matching precision. This is substantially more specific than a generic “deterministic” claim.

The current docs describe world snapshots and recording/replay. A recording captures a snapshot plus later mutating API calls, and can include queries for divergence checks. The snapshot includes internal state needed to continue, but not user pointers or callback wiring. The image format is experimental and can change; replay requires compatible source/layout and floating-point environment. This is useful debugging prior art, not a promise that an Ichor game is deterministic end to end: application logic, input ordering, callbacks, and serialization remain the engine's responsibility. Box2D's own FAQ distinguishes deterministic replay from rollback determinism.

The official benchmark page is a useful reference, and the 3.2 release article reports roughly triple 3.1 performance for its own workload; this is upstream-reported, version-specific evidence, not an independent cross-engine comparison. It does not establish a fair comparison against Havok or Chipmunk: hardware, workload, precision, build flags, accuracy target, and identical scene semantics must be normalized before using numbers to choose a backend.

## Chipmunk2D: additional 2D alternative

Chipmunk2D is a lightweight C library designed specifically for 2D games, under MIT. Its project lists circles, convex polygons, beveled segments, multiple collision shapes per body, spatial hash or temporal-coherent bounding-box-tree broad phases, sleeping, filtering, ray/shape/AABB queries, contact graph access, and a range of joints suitable for vehicles and ragdolls. Its README reports a multithreaded solver and ARM Neon optimizations in Chipmunk 7.

Chipmunk offers an alternative with a long-standing C API and a compact 2D-focused surface. The documentation found for this review does not make a current cross-platform determinism guarantee or provide a modern, controlled benchmark suite comparable to Box2D's determinism and replay materials. Treat its platform and determinism properties as items to validate, not as absent capabilities. Its project page also notes that development is moving from GitHub to Codeberg, so track the canonical upstream when evaluating release cadence.

## Decision-relevant tradeoffs

- **If evaluating a dedicated 2D backend:** Box2D currently has the strongest directly documented fit for multithreading, replay/debugging, and cross-platform deterministic simulation. Chipmunk2D is a credible MIT-licensed alternative with a mature 2D feature set and a compact C integration surface. Neither is a 3D foundation.
- **If evaluating commercial 3D middleware:** Havok's range and vendor support are relevant, but cost, license rights, source access, target platform coverage, ABI/integration requirements, and Blood interoperability remain unknown until vendor and Blood documentation are available.
- **If considering one backend for all dimensions:** the evidence here does not support that conclusion. A clean engine-owned physics interface may need dimension-specific implementations and capabilities, while preserving a coherent authoring and agent-facing API. Do not erase useful backend-specific features merely to force a lowest-common-denominator API.
- **If determinism matters:** specify the required level (repeatability on one build, worker-count independence, cross-platform lockstep, rollback) before choosing. Box2D's claims are unusually explicit, but snapshots are experimental and application-level determinism is still required. Havok's product claim should be checked against the actual licensed SDK and target matrix. Chipmunk needs direct tests.

## Fair standalone benchmark plan

Run Box2D and Chipmunk in 2D workloads, and Havok only in corresponding 3D workloads; do not compare unrelated 2D and 3D scenes as if they were equivalent. For any shared 2D use case, create a common host harness and record exact engine versions, compiler/toolchain, optimization and floating-point flags, worker count, CPU, OS, and thermal/power mode. Use fixed timestep and seeded, serialized inputs. Export source scenes and metric definitions so runs can be repeated.

Use scene families for: dense stacks and pile settling; broad-phase/query-heavy scenes; high-speed CCD; joint chains and vehicle-like suspension; character movement across steps/slopes; sleeping/wake churn; and large populations. Compare quality and performance together: median and tail step time, throughput, peak memory, contact/query counts, penetration and constraint error, energy drift, sleep stability, tunneling, and state hashes across repeated runs and worker counts. For deterministic candidates, separately test same-build repeatability, thread-count independence, cross-platform hashes on each supported target, snapshot/restore, and replay divergence. Declare accuracy tolerances before tuning; report speed at matched tolerances. Keep engine wrapper overhead measured separately from raw-library costs.

Havok's standalone SDK is not publicly downloadable for an equivalent open benchmark; first establish evaluation access and written benchmark permissions. Never infer its result from Unity's Havok Physics package, which is a separate binary integration and differs in version and host architecture.

## Open questions

1. For [native 2D and 3D](../../../architecture/simulation/physics.md#capability-map), which authoring concepts should match and which [collision rules](../evaluation/stages.md#rigid-gameplay) need separate tests?
2. What determinism contract is required: development replay, same-platform rollback, or cross-platform lockstep?
3. What are the target CPUs/OSes and licensing constraints for distribution? Apple Silicon should be explicit in the matrix.
4. What integration boundary can Blood expose for C/C++ libraries, callbacks, memory ownership, and build targets? Defer the binding choice until the [target probes](../../blood.md) verify those capabilities.
5. If Havok remains a candidate, obtain current standalone SDK terms, supported target matrix, integration package, API docs, and written answers on determinism and benchmarking.

## Sources

- [Havok Physics product page](https://www.havok.com/havok-physics/)
- [Havok Physics SDK product sheet (PDF)](https://www.havok.com/wp-content/uploads/2025/03/havokphysics-productsheet.pdf?download=true)
- [Havok pricing and standalone product FAQ](https://www.havok.com/)
- [Havok Physics for Unity 1.2 package overview](https://docs.unity.cn/Packages/com.havok.physics%401.2/manual/index.html)
- [Havok Physics for Unity licensing (version-specific)](https://docs.unity.cn/Packages/com.havok.physics%400.1/manual/licensing.html)
- [Box2D repository and feature list](https://github.com/erincatto/box2d)
- [Box2D FAQ: scope and determinism](https://box2d.org/documentation/md_questions.html)
- [Box2D determinism design notes](https://box2d.org/posts/2024/08/determinism/)
- [Box2D 3.1 release notes](https://box2d.org/documentation/md_release__notes__v310.html)
- [Box2D 3.2 release article](https://box2d.org/posts/2026/10/box2d-3.2/)
- [Box2D recording and replay documentation](https://box2d.org/documentation/recording.html)
- [Box2D benchmark results](https://box2d.org/files/benchmark_results.html)
- [Chipmunk2D upstream project](https://codeberg.org/slembcke/Chipmunk2D) (the [GitHub project](https://github.com/slembcke/Chipmunk2D) documents its move)
