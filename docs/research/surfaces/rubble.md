# Two pieces across a route

[Audit](audit.md) · [What the player sees](openings.md) · [Deferred work](evidence.md)

**Proposed test.** Keep the existing damage and support rules. Replay
one prescribed landing across a stream seam. Compare individual pieces
with the simplified drawing at identical poses. Test a grouped collision
proxy separately. A graphics change never selects different collision.

## Known geometry

Use native tile contours and disks in 2D, solids and upright capsules
in 3D. Use flat ground without climbing or jumping. Radii are 0.4 and
0.7 m. Total heights including caps are 1.6 and 2 m. Add 0.05 m once
per side and overhead. Test widths 0.9 and 1.5 m and 3D headrooms
1.65 and 2.05 m with 0.01 m tolerance. Keep walls and blockers 2.5 m
high. Isolate three corridors between the same endpoints.

| Route | Clear width | Expected traversal |
| --- | ---: | --- |
| Short | 2 m | Both when clear. Land A from the left and B from the right, each spanning 1.55 m. Use 0.4 m thick slabs centred 0.3 m before and after the seam. Either alone leaves 0.45 m and stops both. |
| Side | 1.2 m | Small only. Repeat in 3D with a 2 m wide opening and 1.8 m lintel to isolate headroom. |
| Detour | 2 m | Both throughout. |

## Controlled trace

Cache the initial short path. At tick 120 land both pieces. Invalidate
that path and guard the next movement immediately. At 180 settle and
simplify. At 240 wake and remove A as detail changes. Save and cold
restore with B alone in a separate branch. Reverse the removal order in
another branch. At 300 remove the survivor.

Require current guidance until final clearance. Hold the resulting
update through 329. On 300–329 allow manual passage, report planning
pending, keep the detour and [show the distinction](openings.md).
Publish a usable shortcut at 330. Reject the old blocked result at
340 without changing that route. In native runs measure from last
blocker removal to first current, usable route. Fail a delay over
60 ticks or no result by 360.

[Next · Compare the route with the image](openings.md)
