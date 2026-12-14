# C. Stress the moving front

[Front calibration](front.md) · [Image limits](scoring.md) · [Timing](costs.md)

**Proposed variants of scene C.** Keep the controls independent. Do
not infer these behaviors from a ground view of a cloud deck.

## Projection near the horizon

On the y = 0 plane sweep elevation `e` from 15° to −2° over 600 ticks.
Keep the disk at (0, 1000, `2000 + 1000 cot(e)`) in metres down to
4°. Hold its last position thereafter. Extend the caster domain beyond
the terrain. The ideal shadow stays centered at z = 2,000 until 4°.

Try fading the layer's shadow weight from one at 12° to zero at 6°
using smoothstep. In the central 50 m patch require direct-light
transmission within 0.03 of `1 − 0.75 × weight` while the sun is above
the horizon and the clear control is positive. Below it, require zero
direct sun and no residual shadow. Fail a discontinuity or nonfinite
projection. This artificial fade tests a bounded fallback only.

## Streaming, wind and rain

At tick 300 request the next weather tile. Render its available coarse
parent for 12 ticks. Switch detail at 306. Publish the current tile
at 312 and deliver an obsolete revision at 313. Process completions
before sampling the tick, then test contacts and extract the frame.
Reject an obsolete publication, visible seam or more than two ticks
of phase error against a fully resident control. Pause and resume at
the crossing in a separate branch.

For precipitation, shift the bank to z = 2,100 m and hold coverage at
0.9. Place a horizontal roof at y = 40 m with inclusive bounds x = ±10
and z = 2,090–2,110. Keep its surface and terrain resident.

- At tick 0 release one marked drop per integer `i` from −40 to 40.
  At time `t = tick / 60` each unobstructed position is
  `(i + 2t, 100 − 12t, 2100)`. Sweep each preceding open-start,
  closed-end interval. Place the splash at the first intersection.
- IDs −20 through 0 must hit the roof at (i + 10, 40, 2100) on
  tick 300. The other 60 hit the piecewise planar [terrain](inputs.md).
  Use independent segment–triangle intersections. Reject duplicate
  splashes at shared edges, wrong receivers, missed or indoor hits,
  position error over 0.1 m or terrain timing error over one tick.
- Repeat with camera motion. With drops disabled any declared gameplay
  wetness must still agree.

[Next · Score all three scenes](scoring.md)
