# B. Moving lamp behind glass

[Setup](fixtures.md) · [Fog evidence](fog.md) · [Composition](../../architecture/presentation/atmosphere/media.md)

**Proposed, unmeasured.** Look along +Z from (0, 1.5, 0). Use a
3 m wide, 3 m tall opening at z = 5 m with a removable pane and a
wall at 12 m. The fog box spans x = ±4 m, y = 0–4 m and z = 2–10 m.
Include a display-space HUD swatch and text over the shaft.

## Prove distance before judging the light

Turn off lighting, haze and history. Use a unit emissive wall, pure
absorption of 0.1 per metre and a nonreflective straight pane with
transmission 0.5. At the center ray require wall intensity
`0.5 × exp(−0.8)` within 0.01. Without the pane require `exp(−0.8)`.
Change the grid end distance to 7 m while keeping the same medium beyond
it. A second full fog pass or a gap must still fail.

Subtract the no-particle frame. Unit additive sparks at z = 3 and 9 m
must contribute `exp(−0.1)` and `0.5 × exp(−0.7)` respectively
within 0.01. Check alpha smoke with [ordinary over](../../architecture/presentation/atmosphere/media.md#transparency).

**Tint the pane.** Add uniform emission 0.02 per metre inside the fog.
At pane distance `p` use `N = exp(−0.1(p−2))`, `F = exp(−0.1(10−p))`
and RGB transmission `K = (0.25, 0.50, 0.75)`. With a fixed surface
response of 0.1, require the center ray within 0.002 per channel of

`0.2(1−N) + N × (0.1 + K × (0.2(1−F) + F))`.

Slide the pane from 5 to 8 m across the grid end. Expect red to move
from 0.25282 to 0.26243 while green stays at 0.37973. Repeat with the
front spark. Its incremental response must stay constant. Compare
refraction, if offered, with a separate ray reference.

## Sweep and cut

Remove emission and sparks. Restore the pane at 5 m with transmission
0.5 and zero reflection. Use isotropic scattering, albedo 0.8, extinction
0.1/m, diffuse walls of reflectance 0.18 and no ambient. Move a shadowed
white 100 cd point light at y = 1.8, z = 7 m linearly from x = −1 to +1 m
over ticks 60–120. Reverse by 150 and switch off at 180. Place an opaque
vertical slat spanning x = ±0.1 m at z = 6 m. Repeat without it.
Relight at 240, repeat the sweep and cut at 270 to (1, 1.5, 0)
looking at (0, 1.5, 5). Keep a second camera uninterrupted.

Fail a missing or unblocked shaft, foreground leak, [trail](scoring.md)
or any old-view history at the destination. Compare the first frame
against a fresh view at the same tick. Require the untouched view to
match its no-cut run. The opaque HUD swatch must equal the UI-only
control exactly in the same output format. Check text edges over the
correct background.

[Next · Track the shadow of a front](front.md)
