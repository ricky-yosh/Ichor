# Which objects can a view reject?

[Target](README.md) · [Costs and precedents](../../../research/geometry/visibility.md) · [Street](../../../research/geometry/street.md)

**Proposed rule.** Keep a candidate whenever the evidence is uncertain.
Index conservative world bounds covering interpolation, skin, published
hair, wind, displacement and both sides of a transition. Refresh moved
entries before queries. Put missing bounds or pending inserts in an
always-tested list. Rebase the index and queries together. Compare a
flat scan with static cells or a bounds tree plus a refitted moving set.

## Ask the right question

- Test each eye, editor view, planar reflection and probe face against
  its own layers and padded frustum. Include jitter, filter and near-plane
  crossings. A screen-space reflection miss needs a declared fallback.
- For each light and cascade, start with receivers the consuming view
  can use. Extend toward the light to include possible casters, clipped
  only by proven scene or light limits. Include filter margins. A camera
  depth pyramid cannot answer that query. Invalidate cached shadows and
  probes when contributors, authorization or relevant generations change.
- In native 2D invert each layer's camera, parallax and zoom to query
  padded chunks and sprites. Preserve painter, Y, clip and blend order.
  Query blockers along paths to lights separately. Only proven opaque
  coverage permits skipping lower layers. No terrain or 3D depth required.

## Optional rejection after the frustum

Use current opaque coverage. Project the whole bound outward. Reject
only when every sample in the footprint is covered strictly closer than
the nearest possible point of the candidate. Reduce by maximum for
ordinary depth, minimum for reverse depth. Include uncovered samples
at far depth. Round toward drawing. Skip ambiguous near-plane cases.
An occluder proxy must stay inside the actual opaque coverage and never
report a nearer surface.

Previous depth can schedule early draws. Retest deferred work against
current depth before completing this view. Match snapshot, view,
projection, sample pattern and contributor revisions. Draw unresolved
entries on mismatch or overflow. Invalidate affected history on cuts,
resize, edits or lost occluders.

For solid terrain traverse near to far in camera-relative azimuth bins.
Round the candidate span out and proven cover in. Across **every** bin
require a nearer continuous opaque surface from below the candidate's
lowest elevation to above its highest. Rebuild for the current eye and
terrain generation. Never bridge holes with grass, mesh skirts, bridges,
absent cells or uncertain depth order.

[Next · Choose a representation](lod.md)
