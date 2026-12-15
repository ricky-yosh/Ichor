# How much detail can this view see?

[Target](README.md) · [Conventional options](../../../research/geometry/lod.md) · [Ridge](../../../research/geometry/ridge.md)

**Proposed baseline.** Cook authored levels for distinctive silhouettes,
deforming seams and attachments. Generate repeatable reductions for
ordinary props. Preserve material regions, UVs, normals, skin weights and
attachment IDs. Check the worst poses, thin features and mating edges.
Record source hash, units, recipe, tool version, bounds, level error and
fallback per product. Reject incompatible replacements before publication.

## Choose, hold, then batch

1. Use projected coverage for importance and a separate projected
   deviation for each level. Near the optical axis a transverse error
   `e` metres projects to approximately `e H / (2 z tan(FOVy/2))` pixels
   at positive depth `z` and viewport height `H`. In orthographic views
   use `e H / viewHeightMetres`. Include transform stretch. Use the
   closest depth and bound the full projection near edges. Prefer fine
   detail where the bound crosses the near plane. Calibrate simplifier
   scores against the fine asset.
2. Pick the coarsest eligible level meeting that view's error limit.
   Count receiver texels for shadows. Promote promptly above the upper
   threshold. Demote only below a lower threshold for the proposed
   coarser level after a dwell period. Reset on discontinuities. Reserve
   both levels for a short fade or use a compatible geomorph. When
   history is unavailable require a stable single representation. Produce
   valid motion vectors or mark changed coverage for history rejection.
3. Group compatible visible instances by cell, level, material and pass.
   Retain individual IDs. Use clusters of distant buildings or a tested
   impostor only inside its angle, depth and lighting envelope. Authored
   cosmetic cutoffs need their own comparison against unlimited range.

## Keep four decisions separate

A torso mesh change preserves sockets and the [published pose](../../simulation/hair/motion.md).
Choose [hair coverage](../character-shading/hair.md), material shading
and [guide simulation](../../simulation/hair/continuity.md) independently.
Budget guides across views once. Per-view geometry never steps the solver.
Vary one choice at a time and check bounds, coverage, motion vectors and
shadows across combinations. For sprites reuse projected scale and
hysteresis for mips or vector tessellation while preserving anchors.

[Next · When do clusters help?](virtual.md)
