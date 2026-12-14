# Skin under moving light

[Target](README.md) · [Sources](../../../research/character-shading/skin.md) · [Comparisons](../../../research/character-shading/fixtures.md)

**Proposal.** Treat skin as a reflecting surface over scattering tissue.
Keep the surface reflection sharp even where diffuse lighting spreads.
Hair above the face has its own [fiber response](hair.md).

## Authoring inputs

Use linear, de-lit base reflectance with a declared color transform,
normal and microdetail maps, roughness, an energy split for reflection,
a named diffusion profile with RGB distances in millimetres, and
thickness in millimetres with a thin-region mask. Track mesh scale and
UV seams. Separate pigmentation, scattering distances and thickness.
Do not derive the profile or add a fixed red tint from a tone label.
Specify where the profile applies albedo so the same color is never
multiplied twice. Flag baked lighting and missing thickness explicitly.

## Render dependencies

1. Resolve depth, surface identity, profile, normals and motion. Evaluate
   direct and indirect diffuse illumination including light visibility
   from the [groom](hair.md). Keep surface specular, eyes, teeth, hair
   color and the background outside the diffusion input.
2. For a camera-space path project physical distances at the current
   depth and scale. Filter diffuse light only across compatible samples.
   Reject foreign objects and discontinuities using skin region, profile,
   depth and normal. Test lips against teeth and fingers across cheeks.
   Renormalize surviving weights. At sparse support or the screen edge
   blend toward the local approximation. No filter can reconstruct all
   hidden or off-camera illumination.
3. Estimate transmitted light through the ear using light direction,
   thickness and visibility from the light to the entry surface. Include
   external blockers. Suppress on thick regions. When thickness or
   visibility is unavailable, disable this term and report why. Account
   for its energy once alongside diffusion. Test a lit ear, then a
   blocked ear and a thick neck with the same light.
4. Recombine surface reflection and diffuse response before compositing
   foreground hair. Reproject only compatible samples if using history.
   Reject on cuts, disocclusion, changed profiles or stale generations.

Compare a local curvature lookup on low-end devices, gated screen
diffusion in close-ups and a geometry-aware reference at the frame edge.
Score changes in hue, shadow softness, detail and flicker **per material**.
A spatially stable face that loses its authored skin tone fails.

[Next · Compare costs and blind spots](../../../research/character-shading/skin.md)
