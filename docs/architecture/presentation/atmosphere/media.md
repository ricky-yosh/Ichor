# Account for each stretch of air once

[Graph](graph.md) · [Fog options](../../../research/atmosphere/fog.md) · [Doorway test](../../../research/atmosphere/doorway.md)

**Proposed renderer interface.** For a segment looking away from the
camera return added radiance `S` and transmittance `T` in linear color.
A background radiance `L` arrives as `S + T × L`. Consecutive near and
far segments combine as `(S₁ + T₁ × S₂, T₁ × T₂)`. Keep the distinction
between colored transmission and geometric alpha.

## Distances and overlap

- Use physical distance along the view ray, stopping at opaque depth
  or the atmosphere boundary. In a shared interval combine the extinction
  and lighting contributions of air, local mist and cloud before
  integration. Define masks for additions and exclusions. Keep total
  extinction nonnegative. A painted clearing removes only its named fog.
- With a near grid and analytic far fog, begin the far integral at the
  last covered distance. Allocate molecular haze once too. When blending
  approximations, interpolate estimates of the **same** interval. Never
  stack two full camera-to-surface fog results. A sky already integrated
  to space must expose segments or use a compatible approximation.
- Sample lights and occluders along the path for shadowed shafts.
  A bright surface or radial screen streak cannot establish a lit volume.

## Transparency

Let `B` be the already fogged background and `C` the premultiplied
surface color of a thin particle at depth `d` with coverage `a`. For
ordinary over blending use `a × S(d) + T(d) × C + (1 − a) × B`.
An additive spark contributes only its attenuated emission. Sort
intersecting depths or declare the approximation. A particle that
injects density must not also draw that same smoke as an overlay.

For tinted or refracting glass evaluate the transmitted path **from
the pane** to the next surface. Tint only that contribution, add the
surface response, then apply the eye-to-pane interval once. Sampling an
already fogged screen can tint the mist in front of the glass and
attenuate the background twice. Flag missing rays. Compare a thin
pane fallback and qualify refraction separately.

[Next · Test the moving lamp](../../../research/atmosphere/doorway.md)
