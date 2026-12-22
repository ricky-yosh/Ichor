# A · Walk into a streaming lake

[Water rules](../../architecture/simulation/water.md) · [Visual checks](shore-checks.md) · [Controls](controls.md)

**Proposed, unverified.** Use the [64 m cells and barrier convention](../streaming/fixtures.md).
At z = 16 m put a straight bank at x = −12, water at y = 0
and bed depth `D = clamp((x + 12)/2, 0, 4)` metres. Zero depth is dry.
Join west to east at x = 0 with east owning the edge. Start with both
visual bases, west playable and east full detail absent.

## Track and independent answers

At route samples `t = 0…599` set `x = (min(t, 600 − t) − 240)/10` metres.
One sample runs per tick in the uninterrupted case.
A scripted swim probe samples immersion `min(D, 1.25)` with feet on
the bed until that cap. The eye moves independently at `y = −x/6`,
looking along +X pitched down 12° with 60° vertical field of view.
Keep a separate fixed bank view for correctness captures.

- Wet on ticks 121–479. Enter swimming at depth ≥1 m on 140, exit at
  ≤0.5 m on 470. Eye below the surface on 241–359. Check both ties,
  directions, event counts and field identity against the resident run.
- Hold an axis-aligned 1 m cube centred at (2, 0, 20) in the east.
  Clip analytically for 0.5 m³ displaced. At 1,000 kg/m³, gravity
  9.81 m/s² and zero drag, sum all buoyancy samples before constraint
  response. Require 4,905 N upward within 1 N per active step and
  torque magnitude below 0.01 N·m about the centre.

## Controlled arrivals

Request east on 150, admit its complete gameplay set on 220 and release
fine products on 300. Require safe coarse play at 240. Save on 230
and replay the crossing from that checkpoint. On 480 retire east's
fine products, keeping its authorized base. Refine again on 540.

In a separate fault run hold east gameplay data through tick 269.
With a point probe keep route sample 240 pending at the last safe pose.
Advance simulation time while waiting. Recheck the request at tick 270
and execute that sample once. Finish all 600 route samples. Compare by
route index, recording the actual tick separately. In a second run
cancel at 269 and require no stale crossing on 270. Check the
[input trace](../../architecture/simulation/input.md#when-movement-is-blocked).
No fabricated dry interval, duplicate event, fall or force from an
inactive cell.

[Next · Check the handoff](shore-checks.md) · [Stress the field](variants.md)
