# One interval on each side of the waterline

[Surface](water.md) · [Atmosphere graph](../atmosphere/graph.md) · [Shore checks](../../../research/surfaces/shore-checks.md)

**Proposed graph order.** Share the published weather, light and
shadow sample with opaque receivers, including [decals](decals.md).
Filter [protected contributions](../../simulation/weather.md) before
building any colour, depth, reflection or history.

1. For each eye resolve the nearest visible interface and valid entry
   and exit distances against the finite volume and opaque depth. Split
   pixels crossing the waterline by coverage. At an exact surface tie
   use the outgoing ray direction into the next medium. Classify a
   tangent as air. A dry cave below sea level stays dry.
2. Shade sun and local highlights, sky fill, shadowed foam and optional
   caustics. Weight reflection and transmission by angle and index of
   refraction. From below, total internal reflection contributes no
   transmitted light. Avoid counting the same sun in both a reflection
   and a direct highlight.
3. Evaluate each branch from the interface. Use [independent visibility](../geometry/visibility.md)
   for a clipped mirror view. Reject offscreen or hidden screen samples
   and foreground refraction leaks. Fall back to an authorized probe or
   sky for reflection and undistorted depth with absorption for transmission.
   If depth is unknown use the authored deep-water tint. Bound recursion
   and report approximations behind another refractor.
4. Apply [segment transport](../atmosphere/media.md) to the eye interval
   once after mixing the branches. Replace air extinction with water
   extinction inside water. Sort spray, submerged particles and glass
   by the intervals they traverse. Never tint an already fogged frame
   again. Reconstruct, tone map and draw the HUD last.

On a side change reject incompatible pixels. Follow [history and fence
rules](../atmosphere/graph.md#history-and-recovery) on cuts, scale or
generation changes. Rebuild from current inputs when wave velocity or
depth correspondence is unreliable.

[Next · Compare reflection costs](../../../research/surfaces/water.md)
