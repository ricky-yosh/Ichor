# 3D hair motion

[Simulation](../README.md) · [Research and alternatives](../../../research/physics/hair/README.md) · [Milestones](../../../../PROGRESS/hair-motion.md)

**Production target · proposed and unverified.** Follow a character from
a crowd into a close-up during a sprint, a turn and a stop. The part stays
attached to the scalp. Curls spring back, the braid keeps its weave and
loose ends slide over a raised collar. Wind varies across the hair.
Changing cameras or the number of simulated strands introduces no snap.
An artist or agent can identify the first offending lock and replay the
same motion without a game window.

| Authored style | Motion that must survive |
| --- | --- |
| Crop, fringe and flyaways | Skin the base. Allow short tips to flex without exposing roots or collapsing the silhouette. |
| Long loose hair and tied tails | Preserve length and tie points while locks lag, swing, separate and settle against the body. |
| Loose curls | Preserve rest curvature, handedness and volume through compression and recovery. |
| Braids | Carry twist and the authored over/under order through bending. Allow loose tips to move independently. |

## Who owns what?

- **Game and artist** choose the groom, attachment and interaction policy
  in code or through [shared tools](authoring.md). A guide is a simulated
  curve. Followers are the visible strands or clumps it drives.
- **Ichor** owns stable keys, cooked guide and follower maps, instance
  lifetime, pose and wind samples, [collision requirements](contacts.md),
  time, authority, diagnostics and snapshot compatibility.
- **A replaceable solver** owns numerical integration, constraints, contact
  search and response, hot buffers, warm starts and optional learned state.
  It declares its capabilities, state transfer and reset limits.
- **The renderer** consumes immutable deformation samples and their
  history. It may expand followers on device. It cannot advance the solve
  for each view.

First compare XPBD (extended position-based dynamics) on guide chains
against a simple chain. Retain material frames for twist-sensitive locks.
Allow different groups to use different solvers under one contact owner.
Negotiate missing capabilities and explicit fallbacks through the
[physics agreement](../../../decisions-made/physics-backends.md). Native
2D rigs, shading and engine-wide quality policy remain separate.

[Next · Bind and edit a groom](authoring.md) · [Step and restore](motion.md) · [Change detail](continuity.md)
