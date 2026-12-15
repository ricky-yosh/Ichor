# Atmosphere evidence and tradeoffs

[Shipping target](../../architecture/presentation/atmosphere/README.md) · [Benchmarks](fixtures.md) · [Milestones](../../../PROGRESS/atmosphere.md)

**Research only.** No measurements on Ichor hardware. The recommendations
below are comparisons to run. No dependencies or presets are approved.

| Track | Keep available | Spend more when the cheaper path fails |
| --- | --- | --- |
| [Sky and haze](sky.md) | Authored gradient, sun and ambient curves, distance-dependent attenuation | Compare Hillaire's tables for a changing sky and terrain. Test richer transmission at low sun. |
| [Local fog](fog.md) | Height fog and bounded local shapes | Test a shadowed grid for moving lights, overlaps and interrupted shafts. |
| [Clouds](clouds.md) | Moving layers with a matching shadow field | Try ray-marched profiles for weather fronts, then local voxels for traversable banks. |

The source notes distinguish shipped game reports from released engine
code, reference implementations and proposals. A render feature in
one game establishes neither target coverage nor a Blood binding.

## Questions for Fast Preview / Balanced / Final

| Candidate controls | Check before grouping settings |
| --- | --- |
| Sky lookup resolution, RGB vs scalar transmission, environment refresh cadence | [A](valley.md) measures long-path tint, contrast and stale reflections. |
| Fog range, grid dimensions, slice spacing, light and shadow caps, filter and history weight | [B](doorway.md) isolates the moving shaft, glass depth and trails. |
| Cloud shape, view and light steps, scattering approximation, shadow extent, resolution split | [C](front.md) tests parallax, missing interiors and detached shadows. |
| Render scale, history, overlap and switch policy | Check the [first changed frame](scoring.md) and [old plus new memory](costs.md). |

Test a spatial path without history. Register exact combinations before
timing them. Test the [proposed combinations](../../architecture/presentation/presets/matrix.md) together too.

Keep game time, authoritative visibility, physical distances, authored
front paths and view permissions fixed. Compare one knob at a time and
then the complete combination. A preset cannot silently remove a required
effect. Prefer the least expensive passing option on each target.

[Next · Freeze inputs and test concealment](fixtures.md) · [Cost protocol](costs.md)
