# Physics architecture decision guide

**Recommendation for review.** Benchmark Jolt as one 3D baseline and Box3D as an early portable C17 challenger. Run Rapier in both dimensions, compare Box2D on the same 2D fixtures, and use PhysX or Bullet as an independent 3D challenger. Havok belongs in the comparison if SDK access and distribution terms fit. Separately compare classical and learned methods for deformables and fluids.

**Why this changes the choice.** A good rigid-body solver may still require a second 2D implementation, a fluid solver, or a bridge to GPU cloth. The cost of building and testing those boundaries belongs in the selection alongside the cost of stepping the world.

| What are you deciding? | Read |
| --- | --- |
| Which rigid-body backends fit game features and target devices? | [Box3D versus Jolt](rigid/box3d.md) · [Jolt and Rapier](rigid/jolt-rapier.md) · [PhysX and Bullet](rigid/physx-bullet.md) · [Havok and Box2D](rigid/havok-box2d.md) |
| Can a GPU or multiphysics system handle the workload end to end? | [Newton, Warp, and MuJoCo paths](multiphysics/gpu-solvers.md) · [Coupling and classical alternatives](multiphysics/coupling.md) |
| What does the learned component actually predict? | [NeDO, tinyNeDO and experimental Newton integration](neural/nedo.md) · [NeRD and other methods](neural/other-methods.md) |
| Which stage could change independently? | [Rigid constraints, character movement and a cosmetic cape](evaluation/stages.md) |
| Can a character learn to walk, fall and get up? | [Character Control choices](locomotion/README.md) · [Model comparison](locomotion/evidence.md) · [Four-way trial](locomotion/fixtures.md) |
| How should 3D hair move from close-ups to crowds? | [Guide chains, rods and learned updates](hair/README.md) · [Motion and contact tests](hair/fixtures.md) |
| What evidence would justify a choice? | [Independent review](evaluation/review.md) · [Standalone benchmark](evaluation/benchmark.md) · [Blood and agent tooling](evaluation/blood-and-tooling.md) |

All configurations use the [agreed backend boundary](../../decisions-made/physics-backends.md).

### Three viable engine designs

1. **One backend family across 2D and 3D.** Rapier gives us a way to test whether shared concepts reduce adapter and authoring work. Qualify each dimension's controller, query, save, and replay behavior independently.
2. **Independent rigid-body backends.** A pairing such as Box2D with Jolt, PhysX, or Bullet lets each dimension use its strongest implementation. Ichor would own consistent units, event timing, queries, and diagnostics while exposing genuine differences such as supported joint types.
3. **Rigid gameplay plus specialist simulation.** A CPU solver could own gameplay contacts while a GPU solver animates cloth against moving colliders. If the cloth must lift a game object or fluid must drive a boat, feedback becomes gameplay state. Compare a coupled solver with an explicit exchange of forces, including restore cost and the latency before gameplay sees the result.

**First physics decision for Ricky.** Should a project be able to opt into two-way gameplay coupling, while visual-only effects can follow the world one way? I recommend exposing both as explicit capabilities. That leaves room for general-purpose gameplay and gives networking and debugging tools a way to discover which state affects a simulation tick. All selections and performance targets remain open.
