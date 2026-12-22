# A · Score the waterline

[Track](shoreline.md) · [Transport](../../architecture/presentation/surfaces/transport.md) · [Measurement](costs.md)

**Proposed rejection rules.** Use [paired controls](controls.md). Start
with still water, a sun, fog, striped bed, a post at (−3, 0, 19) and
a fixed HUD. Aim the bank view from (−15, 3, 16) along +X, down 13°,
vertical field 30°. Place a flag at x = 5, y = 5…7. Move linearly from
z = 15 to 17 in 60 ticks and back in 60, repeating. Its mirror image
falls inside this view, its direct image above it. Include the flag in the authorized visual base.

Score the seam, bed, bank, flag and waterline wherever visible on ticks
150, 220, 240, 300, 360, 480 and 540 and at actual publication.
For the delayed route record both the actual tick and [sample index](shoreline.md#controlled-arrivals).
Compare against the resident control at the same pose and simulation time.
Require drawable coarse coverage through admission and fine withdrawal.
Check both refinements against the forced-level control and full-detail
transition limits. Withhold the sole valid base separately. Expect
blocked view readiness and an explicit reason.

- Compare against analytic volume clipping and a fully resident render.
  Fail a dry hole, joint crack, duplicate edge, foreground colour pulled
  behind the post, HUD change or waterline displacement over one output
  pixel. Bound the foam source to `0 < D ≤ 0.25 m` in this still case.
  Check both its presence and zero dry-bank coverage before filtering.
- In a calibration inset look straight down through 2 m of air and 3 m
  of water at unit radiance. Set extinction to 0.1 and 0.4 per metre,
  reflection black, no in-scatter. With normal-incidence transmission
  fixed at 0.98 expect `0.98 × exp(−1.4)` within 0.005 per channel.
  Reverse the ray with the same segment lengths. Test a submerged ray
  at 60° from normal, water index 1.333 to air 1. Require zero direct
  transmission. Compare any stacked glass fallback separately.
- Demand the flag within one pixel in the planar path. For a screen
  miss require the declared probe or sky, with no hole or old flag.
  In separate forks revoke flag permission at 220, cut the bank camera
  underwater at 300 or switch detail at 360. Fail protected pixels,
  trails or invalid history.

[Next · Challenge the flat lake](variants.md)
