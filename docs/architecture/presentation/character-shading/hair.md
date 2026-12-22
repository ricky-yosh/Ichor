# Hair from pose to pixel

[Target](README.md) · [Sources](../../../research/character-shading/hair.md) · [Motion handoff](../../simulation/hair/motion.md)

**Proposal.** Read the published tick pair, interpolation factor, pose
and asset generations, bounds, guide positions and frames, detail map,
previous samples and reset reason from `72dee76`. Deform cards or expand
followers from the same pose. Lease inputs through the last consuming fence.
A shadow view, reflection or second camera never steps simulation.

## What to cook

Bind root-to-tip curves and fitted card clusters to stable guide groups.
Keep rest offsets, radius in metres, taper, part and density by group.
Bake card coverage mips, depth, root masks and tangent flow in a declared
frame. Store linear reflectance **or** absorption with units and a versioned
conversion, plus longitudinal and azimuthal roughness and cuticle tilt.
Validate tangent orientation, scale and fallback coverage at cook time.

## Three independent comparisons

1. **Shape and visibility.** Filtered cutout cards bound storage and
   work well for solid locks. Edge-on planes, crossed layers and isolated
   wisps expose them. Compare ordinary cutouts, alpha-to-coverage with
   multisampling and jittered coverage with history. Binary thresholds
   can crawl, few samples quantize opacity and stale history trails.
   For close-ups compare bounded layers of visible strand fragments.
   Log fragment loss and overdraw. Test a hard capacity limit with a
   deterministic cheaper resolve or card fallback. Cap both memory
   and admitted geometry.
2. **Fiber response.** Start with shifted tangent highlights and a tinted
   backlight term. Check them under a rotating key. Compare surface
   reflection (R), through-fiber transmission (TT) and one internal
   reflection (TRT). Test a separate inter-fiber scattering approximation
   for dense pale hair. A backlight tint cannot fill a shadowed blond
   lock correctly from every direction. Keep the light budget bounded
   as density changes.
3. **Light visibility.** Compare filtered card shadows and a depth-based
   attenuation estimate with layered opacity along the light ray. A single
   front depth loses gaps between locks. Accumulate transmittance for
   both hair and skin receivers. Avoid applying the same loss twice when
   estimating multiple scattering. Camera coverage alone misses hidden
   casters.

## Movement

Derive motion from corresponding deformed samples and each view's previous
transform. Use separate promotion and demotion thresholds. If both
products cannot fit through the transition, retain the cheaper resident
one and report the deferral. Match projected coverage and light
transmittance across the blend. Avoid double opacity. Reject history
where correspondence fails or new surfaces appear. Honor the [reset
rules](../../simulation/hair/continuity.md) per view. Check spatial
coverage before judging [temporal reconstruction](../anti-aliasing.md).

[Next · Light the skin under the fringe](skin.md)
