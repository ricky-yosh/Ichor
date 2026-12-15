# Optional virtualized geometry

[Target](README.md) · [Production evidence](../../../research/geometry/virtual.md) · [Fly-through](../../../research/geometry/flight.md)

**Proposed experiment.** Start with rigid opaque architecture. Whole-object
LOD can spend triangles on the far end of a long façade to preserve one
near ornament. Smaller regions can refine separately, at a cost in build
time, metadata, traversal and material binning.

## Separate three investments

1. **Resident groups.** Cook connected triangle clusters. Group neighbours,
   simplify their union with outer edges fixed, repartition and repeat.
   Record the dependency graph, conservative descendant bounds, monotone
   error estimates and material ranges. Check shared topology and decoded
   positions across group and modular asset seams. Test a fixed cluster
   partition before enabling adaptive detail.
2. **View selection.** Traverse by projected error and visibility. Select
   a compatible cut covering each required region once. Replace complete
   groups together. Log parent and child decisions. Compare compute
   compaction plus indexed indirect draws with ordinary submission.
   Mesh shaders and a visibility buffer with deferred material evaluation
   are separate options. A software raster path needs its own depth,
   coverage, atomics, derivative and resolve tests.
3. **Paging.** Only if residency limits useful detail, pack locality
   and dependency information into versioned, checksummed pages. Keep
   roots and traversal metadata available. Request missing refinements
   asynchronously across all views under a bound. Use the
   [resident cut and generation rules](streaming.md) during misses.

Cook a conventional product for unsupported devices, materials or passes.
Report an explicit diagnostic when no valid combination exists. Verify
depth, velocity, picking, reflection and shadow agreement when mixing
paths. Collision always uses separately authored gameplay data.

**Defer expansion.** Posed skin, morph targets and moving attachments
can invalidate rest errors, bounds and occlusion assumptions. Sparse
leaves lose area under simplification. Masked stacks cost fill, wind
moves bounds and two-sided cards invalidate simple facing tests.
Require animated bounds, pose and coverage comparisons, stable velocities
and a measured advantage over conventional vegetation or skinned levels
for each class.

[Next · Who owns missing detail?](streaming.md)
