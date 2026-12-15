# A. The same valley at noon and sunset

[Setup](fixtures.md) · [Sky evidence](sky.md) · [Cloud variant](front.md)

**Proposed, unmeasured.** Use the [8 km valley](inputs.md). Place the
eye at (0, 100, 0) looking along +Z. Use the emissive pairs to isolate
haze at three distances. For the separate lighting run, inspect the
ridge, flanks and horizontal 20 m square diffuse panels at (±50, 1, 300).
Mask direct sunlight on the left probe only. Add a 2 m radius polished
sphere at (0, 100, 50) reflecting the environment. Pin reference masks.

## Paired shots

- Use a solar azimuth of 12° from +Z toward +X. Hold elevation at 60°
  for ticks 0–119. Smoothstep to 4° by tick 479 and hold. Repeat each
  endpoint from cold. Record the disk in an additional sun-facing view.
  Compare reflection direction against a synchronized environment.
- Keep source irradiance, air profile, ground and exposure fixed. Disable
  clouds and local fog. Capture direct-only, sky-only and combined
  lighting with and without **camera-path** haze. Repeat with a denser
  aerosol profile. Do not retune the fallback between endpoints.
- Compare authored curves, a daylight model and atmospheric tables.
  Check scalar against RGB transmission. Use an independent reference
  integration at the same scale and solar angles, including multiple
  scattering. Compare to a second calculation for fixed clear air.

## Proposed failures

Apply the [image protocol](scoring.md). Check color separately on the
horizon, near and far ridges and sky-lit receiver. For each gray pair
use contrast `(Ybright − Ydark) / (Ybright + Ydark)` from mean linear
luminances. Fail absolute contrast error above 0.05 or direct and sky
irradiance errors over 10% on their respective positive controls.

Reject a duplicate disk, disk center over 0.25° from the light direction,
a stale noon reflection at sunset or a one-frame flash during a table
refresh. Compare against the reference trajectory. Sunset does not
require a universal tint or identical contrast loss in every direction.

[Next · Test depth through a pane](doorway.md)
