# A light behind a wall

[Existing comparisons](../subsystems/presentation/lighting.md) · [Scoring](light-checks.md) · [Evidence](evidence.md)

**Proposed fixture.** Use the [common capture controls](controls.md)
in native XY and on the XZ floor of a 3D room. Take one tile as one
metre. In floor coordinates `(u, v)` enclose two matte rooms from
u = −6 to 6 and v = −5 to 5. A solid wall spans v = −0.5 to 0.5.
Leave a doorway from u = −1 to 1 with a flush, opaque sliding slab.
In 3D close walls to a 4 m ceiling. Use a point lamp 2 m high. In 2D
use the same floor rays and explicit blocker layers.

## Known answers

Place white 0.4 m square floor patches at (−1.5, 2), (1.5, 2) and
(4.5, 2). Put the lamp at (−1.5, −2). A straight ray through the
open door lights **the right inner patch**. The left stays dark.
Mirror the lamp to (1.5, −2) to reverse the answer. The outer patch
remains sealed. With the door shut all three are dark.

| Tick | Change at the snapshot boundary |
| --- | --- |
| 0–59 | Start closed. Capture the lamp and wall contribution separately. |
| 60–239 | Open. Pan one metre over 120 ticks starting at 90. Keep all patches and the doorway shadow edge visible. Hold a second view fixed. |
| 240, 300 | Shut, then reopen without moving the lamp. |
| 360, 420 | Mirror the lamp with the door fixed, then turn it off. |
| 480–599 | Restore the lamp. Switch detail as the actor leaves the main view at 540. Retain an authorized reflection witness in 3D. |

Use fixed white and red lamp runs. Separate direct light from full
bounce. Repeat with door motion during the pan and a cut on closure.
Record tick, light, blocker, view, history and probe revisions.

[Next · Reject a leak, flicker or late update](light-checks.md)
