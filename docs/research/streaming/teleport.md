# B · North loses to east

[Controls](fixtures.md) · [Commit rule](../../architecture/runtime/streaming/activation.md) · [Costs](costs.md)

**Proposed ordering test.** Use signed cell keys. Start in (0, 0)
with cold north (0, 8) and east (8, 0). In 2D start at (32, 32) m.
Land at (32, 544) north or (544, 32) east with +Y north. In 3D
use those pairs as XZ with +Z north at y=6. Give each destination a
distinct actor, arrival trigger and required route. In 2D land on a
one-way platform beside a locked gate. In 3D use a bridge above a floor
at y=0. Require the correct surface, open exit and blocked route.

| Tick | Deliver before the barrier | Required observation |
| --- | --- | --- |
| 1 | Accept north and stall its read | Source remains playable. |
| 4 | Accept east on the same channel | Supersede north. No actor from either destination yet. |
| 8 | Supply east proxy for the authorized preview | Drawable, inactive, detail pending. |
| 10–11 | Supply collision, then actors | At 12 CLI and editor identify the missing navigation link. |
| 14 | Release the east link | One move and one arrival. First sweep, support query, actor lookup and path succeed before any full-detail frame. |
| 20 | Deliver north success anyway | No north spawn, activation, player move, trigger or replacement of the east view. |
| 24 | Publish east detail | Same gameplay state as the matched coarse run. |

## Force contention

Use [this byte ledger](pressure.md) for the main run. Separately let north finish
before east is ready, in the same barrier as the redirect, or after east.
Lose the east reply and retry with the same scoped key and payload.
Require one intent and sequence. In a separate run submit a deliberate
new trip with the same method and a fresh key. Require a new sequence.
Deliver an old failure and a duplicate success. Trace all callbacks,
actors and effects, including any created and removed inside one tick.

Time out a still-pending east request at tick 34. Withhold each
gameplay requirement beyond that deadline, occupy the landing or
change the save revision. Reject obsolete preparation. Stay safe at
source and name the blocker. A separate north consumer must retain
its shared product without reviving the cancelled trip.

Restart from an explicit checkpoint at 12 or 15, then deliver callbacks
from the old epoch. Expect the saved source or east respectively with
no new arrival. Where supported, repeat across an authority handoff.

[Next · Prove the transition fits](pressure.md)
