# Which physics stage is worth changing?

**Proposed experiments, unmeasured in Ichor.** Start from the [backend
boundary](../../../decisions-made/physics-backends.md). Compare [Box2D](../rigid/havok-box2d.md)
in native 2D and [Jolt](../rigid/jolt-rapier.md) in 3D. Neither is selected.
A library can keep its solver private. Test an alternative in a separate
harness when swapping one stage would require a fork.

## Rigid gameplay

Use the [existing fixtures](fixtures.md) and change one variable at a time.

| Stage | Experiment | What would justify a change? |
| --- | --- | --- |
| Collision | Try a different bounding-volume tree update policy on `queries-churn-v1`. Check fast bodies separately in `ccd-v1`. | Lower tail cost with the same filtered hits and no increase in missed impacts. |
| Contacts and joints | Sweep Box2D substeps on `2d-drop-stack-v1` and `2d-joints-v1`. [Solver2D](https://github.com/erincatto/solver2d/blob/main/src/solve_tgs_ngs.c) illustrates reusing local contact anchors across substeps. | Less penetration or joint drift at equal tick cost. Check rotating contacts for stale anchors. |
| Stiff constraints | Compare [Augmented Vertex Block Descent](https://github.com/savant117/avbd-demo2d) (AVBD) on a matched supported joint chain with increasing payload. It updates local blocks, multipliers and penalties without a learned model. | Better stability at matched cost including warm-start state. The linked 2D demo establishes no 3D advantage. Evaluate `3d-joint-chain-v1` independently. |
| Character movement | Repeat the step and moving-platform fixture with fixed commands and the same casts. Vary grounding and [stair policy](https://github.com/jrouwe/JoltPhysics/blob/master/Jolt/Physics/Character/CharacterVirtual.h). | Fewer erroneous grounding ticks and less endpoint error without changing unrelated rigid contacts. |
| Character locomotion | [Compare four controllers](../locomotion/fixtures.md). Isolate rules versus learned corrections on matched motion. Test direct generation without reference playback. | [Better crossings or recovery](../locomotion/scoring.md) within response, foot-slip, replay and CPU limits. |

Tree traversal, local anchors and replay comparisons transfer between
dimensions. Contact geometry does not. Slide a 2D character across adjoining
edges and test a one-way platform from both sides. [Neighboring ghost vertices](https://github.com/erincatto/box2d/blob/main/docs/collision.md)
suppress false seam normals. Locking a 3D axis supplies neither adjacency
nor the gameplay rule for passing through from below.

## One-way cosmetic cape

Drive a short cape from a recorded shoulder pose and moving capsule. Turn,
sprint, stop and teleport. Replay the same inputs with the cape disabled.
Gameplay poses, contact events and tick hashes should agree within the
declared replay profile. The cape receives poses and never drives gameplay.

Compare [XPBD and VBD](../multiphysics/coupling.md) with a supported
[tinyNeDO](../neural/nedo.md) path on matching meshes and contacts.
Measure stretch, penetration, jitter, reset behavior and nonfinite updates.
Keep a classical cape or authored animation if the learned path loses.
Run `cloth-contact-v1` separately. Missing self-contact makes that profile
unsupported. For a closer optimizer comparison hold Newton's model and
contacts fixed and compare VBD to [experimental SolverNeDO](../neural/nedo.md#experimental-newton-integration).

Before considering gameplay feedback, use the
[free two-way contact fixture](fixtures.md) and its momentum, reaction lag,
strain and penetration measures. Test checkpoint restore and first divergent
tick with optimizer history retained.

Follow the [benchmark protocol](benchmark.md). Include collision, inference,
copies, synchronization and competing rendering in tick and frame tails.
Apple unified memory still needs synchronization. [Blood gates](../../../../PROGRESS/decisions.md)
B-01–04 and B-07–08 leave native calls, ownership, scheduling, GPU sharing
and numeric replay open.

**Evidence links only.** [M5 physics](../../../../PROGRESS/matrix.md#cap-phys--physics-adapter-boundary-invariants)
PHYS-CAP-001, PHYS-EVENT-001, PHYS-TRANSFORM-001 and PHYS-SNAPSHOT-001 cover
related boundaries. [M7 performance](../../../../PROGRESS/matrix.md#cap-perf--performance-measurement-and-regression-contracts)
PERF-01–03 and PERF-06 guide comparisons. No new gates or dependencies.
