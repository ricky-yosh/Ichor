# Catch a false opening

[Route geometry](rubble.md) · [Mask controls](../geometry/masks.md) · [Detail checks](../geometry/checks.md)

**Proposed.** Compare these observations by tick, actor, route, world
revision and presented frame. Use a game planner or the declared
navigation service. Leave provider choice open.

1. **Can the actor fit?** Derive free widths and heights from the
   authored solid union, independent of the runtime. Sweep each shape
   in both directions at the centre and near the clearance limits.
   Attempt the same trips with the controller in separate replay
   branches. Check first contact, headroom and passage at every change.
2. **Will a path lead there?** Compare fresh and cached queries, next
   movement segments and route-specific reachability against a full
   rebuild. A valid detour cannot hide a bad shortcut. Reject stale
   completions and crossings into occupied space. When the last piece
   leaves, allow manual passage. While planning lags, show a pending
   route indicator and withhold automatic guidance through the gap.
   Require the indicator to match planner status on every frame,
   including on restoration and the first current update.
3. **Does it look passable?** Capture fine and simplified versions from
   the approach, reverse, oblique and overhead views. Tag each piece,
   jamb, lintel and the contrasting floor beyond. Compare visible
   openings in final colour as well as pre-AA coverage and depth.
   In calibrated XY plan and 3D front views measure the connected
   gap between visible edges at the bottleneck. Fit the actor's
   clearance outline against that gap. Require agreement with sweeps,
   including on the first switch and restored frames.

Pin contrasting floor and rubble materials. Require [3:1 contrast](readability.md)
across at least 95% of each visible blocking edge in the final image.
A matching depth buffer cannot excuse invisible rubble. At 1080p
reject a silhouette error over 2 px, an unexplained switch
step over 1 px or **any** false opening or closure regardless of area.
Repeat without decorative dust, then with it. Repeat through eviction,
save during a pending rebuild and a duplicate clear. Require one owner,
one removal per piece and no replayed break cue.

Check the first divergent observation in deliberately broken copies.
Hiding B after A clears must fail visible fit. A phantom collider
after clearance must fail the sweep. Swapped equal-area openings must
fail the corresponding local masks. Reusing the cached shortcut at
120 must fail path validation before the actor moves.

[Next · Review what a preset may change](quality.md)
