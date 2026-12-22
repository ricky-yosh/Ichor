# Visibility and geometry detail

[Rendering](../rendering.md) · [Comparisons](../../../research/geometry/README.md) · [Checks and milestones](../../../../PROGRESS/geometry.md)

## Shipping target

Walk from a crowd into a shop. See a passer-by behind the camera in the
mirror and a moving shadow from across the street. Fly over a forest,
turn back to read a carved lintel and cut to another district. Keep the
skyline, thin railings, moving canopies and openings intact, including
the first frame after a cut. On a smaller device allow less relief while
keeping meaningful silhouettes, contact shadows and navigation cues.
In native 2D pan and zoom through parallax layers without missing a tile,
reordering a sprite or dropping an offscreen light blocker.

Every supported view needs a drawable representation of the authorized
scene within its declared time and memory limits, even during reload or
detail pressure. A faster incomplete picture fails. An agent should be
able to explain one missing contribution from a capture and reproduce it
through the same tools as the artist. **Proposed, unverified.**

## Recommended division

- **Ichor** extracts one [immutable snapshot](../rendering-design.md).
  Keep stable identities, bounds, layer and pass masks, authored intent,
  error units, generation leases and [fallback obligations](streaming.md).
  The cooker can swap reduction tools behind these asset contracts.
  Apply [observer permissions](../../simulation/weather.md) before queries.
  No render decision changes targeting, collision, navigation, simulation
  activation, save data or replay.
- **Each view** derives [candidates and exclusions](visibility.md), then
  chooses [detail](lod.md) within its own projection and budget. Share
  source data and compatible work. Keep decisions explainable per pass.
- **The renderer** can replace the index, CPU or GPU tests, draw
  compaction and residency strategy behind that boundary.
  Start with conventional meshes and bounded instance batches. Compare
  [resident clusters before paging](virtual.md) on dense static assets.

Vary error, range, instance granularity, occlusion effort, transition
reserve, shadow detail and cache size independently in the
[three preview presets](../presets/matrix.md). Measure each combination
before approving a backend or minimum device.

[Next · When may a view discard work?](visibility.md)
