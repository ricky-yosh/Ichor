# What can the frame skip without changing the game?

**Proposed comparisons, unverified.** In both [reference games](../../decisions-made/game-targets.md),
hiding pixels must leave gameplay intact. The [frame contracts](../../architecture/presentation/rendering-design.md#testable-contracts)
cover snapshots, history, passes and capture. Use the [matrix](../../../PROGRESS/matrix.md)
and the following scope reviews for the behavior under test.

| Read next | First comparison | Proposed scope |
| --- | --- | --- |
| [Character Control](../physics/locomotion/README.md) | Compare authored, powered and both learned methods on the same course | M5 `GAP-PHYS-LOCOMOTION` stays optional. A visual switch cannot change the controller. |
| [Visibility](../geometry/README.md) | Grassy ridge versus flat ground, camera versus shadow and reflection views | M6 `GAP-RENDER-VISIBILITY` and `GAP-RENDER-LOD` |
| [Guide motion](../physics/hair/README.md) and [character shading](../character-shading/README.md) | Separate guide contact from moving hair, face and armor under the same light | M5 `GAP-PHYS-HAIR`, M6 `GAP-RENDER-HAIR-MOTION`, `GAP-RENDER-HAIR-SHADING` and `GAP-RENDER-SKIN` |
| [Particles](particles.md) | Edit one impact, replay its contacts and vary overlap | M6 `GAP-RENDER-PARTICLES` covers authoring, CPU/GPU execution, collision and overdraw. [Warning survival](../surfaces/cues.md) remains `GAP-RENDER-CUES`. |
| [Destruction](destruction.md) | [Wall, gallery and district](destruction-scenes.md) | M5 [simulation](../../architecture/simulation/destruction/README.md) covers `GAP-PHYS-FRACTURE`, `GAP-PHYS-SUPPORT` and `GAP-RUN-RUBBLE`. M6 [visible openings](../../../PROGRESS/destruction.md#m6-visible-rubble) use `GAP-RENDER-RUBBLE`. |
| [Streaming](../streaming/README.md) | Cross a boundary and supersede a delayed request | M6 `GAP-RENDER-STREAM` covers residency. M8 `GAP-STREAM` covers world streaming. `GAP-WORLD` covers authoring. |
| [Fog](../atmosphere/doorway.md) | Move a lamp behind glass, then cut the camera | M6 `GAP-RENDER-FOG` covers local volumes. M5 `GAP-RUN-WEATHER` covers gameplay concealment. |
| [Water and decals](../../../PROGRESS/surfaces.md#scope-checklist) | Cross a shoreline and restore a marked gate across a seam | M5 `GAP-RUN-WATER` covers gameplay. M6 `GAP-RENDER-WATER` and `GAP-RENDER-DECALS` cover the visuals. |

Use [matched preview replays](../presets/replay.md) across systems.
The [earlier ranking](adjacent.md) explains which risks motivated these tests.

## What we can specify now

Game code chooses features and declares authority. Keep [physics adapters](../../decisions-made/physics-backends.md)
replaceable. A developer or agent should be able to pin a scene revision,
edit one typed parameter through the [shared tools](../subsystems/tools/control.md),
replay the same ticks, inspect structured reasons and compare captures.
No GUI or raw GPU handle should be needed. For example, select a missing
tuft by instance ID, compare its camera and shadow rejection reasons,
edit its bounds in a disposable copy and recapture the same frame.

Use M3 `GAP-AGENT-SURFACE` for inspection questions and M4
`GAP-ASSET-VARIANTS` for cooked alternatives. The [Apple Silicon protocol](measurement.md)
gives a starting point for M7 measurements. These are routes through the existing
[milestones](../../../PROGRESS/milestones.md). No new dependency,
acceptance contract, registered fixture or verified result is implied.
