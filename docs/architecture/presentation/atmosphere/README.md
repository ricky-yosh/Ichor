# Atmosphere and weather

[Rendering](../rendering.md) · [Evidence and alternatives](../../../research/atmosphere/README.md) · [Milestones](../../../../PROGRESS/atmosphere.md)

## Shipping target

**Proposed and unverified.** Walk from a sunlit ridge into a foggy
building, look back through glass and fly up through a moving weather
front. As the sun sets, its disk, direct light, sky fill, reflections
and the color and contrast of distant terrain agree. Clouds cast moving
shadows across hills. Lights illuminate mist and blockers interrupt
shafts. Moving particles, cuts, split views and streaming boundaries
leave no trails or seams. The HUD stays clear.

On smaller devices preserve the time of day, weather location, depth
order and legibility with simpler layers, lighting and shadows. A
concealed enemy stays concealed even with all cosmetic fog disabled.
Test native 2D, indoor lighting, close clouds and low-cost rendering
separately. Passing a distant panorama covers only that case.

## What stays portable?

- **Ichor** defines a versioned atmosphere asset with a reference up
  direction, ground level and curvature, sun direction and source
  irradiance, molecular and aerosol density profiles, scattering and
  absorption per metre, phase parameters and ground reflectance. Keep
  authored colors in a named linear space. Store local medium shapes,
  masks, falloff, stable IDs and the [weather tracks](../../simulation/weather.md).
- **The renderer** consumes one immutable snapshot. Its [graph](graph.md)
  can exchange lookup tables, direct integration, fog grids, cloud layers,
  ray marching, shadows and reconstruction without rewriting the assets.
  Keep sample counts, cache layouts and device handles private.
- **People and agents** inspect the same typed values and effective
  per-view settings. Use [revision-checked edits](../../tooling/agent-authoring.md)
  to move a bank of fog, paint a front or adjust an aerosol profile.
  Report affected products, fallback reasons and captures. Preview
  scrubbing stays separate from the game clock.

Start with an authored sky, consistent sun and ambient curves, distance
haze, height fog and a [moving cloud layer](clouds.md). Compare each upgrade
against [the same three scenes](../../../research/atmosphere/fixtures.md).
The [preview presets](../presets/matrix.md) propose combinations for testing.

[Next · Resolve gameplay visibility](../../simulation/weather.md) · [Schedule light and air](graph.md)
