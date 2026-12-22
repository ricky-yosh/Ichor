# Catch an attractive wrong frame

[Controls](fixtures.md) · [Companion checks](variants.md) · [Costs](costs.md)

**Proposed screens at 1080p.** Freeze the [full-scene inventory](masks.md),
thresholds and reference masks before timing. Score every frame and view.
Keep raw pre-AA samples and the final image. Retain the first mismatch,
adjacent frames, worst example, view matrices, candidate IDs and reason
trace.

1. **Rejection.** With identical geometry compare contributing stable
   IDs, coverage, depth, shadow caster and receiver masks, reflected
   IDs and final contributions against exhaustive submission. Compare
   transparent layers before blending. Preserve draw order and define
   tie handling, sample precision and depth tolerance in the manifest.
   Fail any lost contribution, forbidden ID, sprite reorder, stale view
   or late reveal, even for one frame. Extra submissions count as cost.
2. **Detail.** Against the finest source compare named feature masks,
   silhouettes, depth and linear color by region. Map proxy and cluster
   IDs to source regions. Fail a missing protected feature, an open
   seam, a duplicate surface or a lost shadow. Screen for at most 2 px
   symmetric outline distance on solid features and 5 percentage points
   absolute coverage error per tagged 32 × 32 foliage patch. Pin separate
   depth, color and secondary-view tolerances. Check glints and shimmer
   at speed as well.
3. **Popping.** Compare before and after a switch at the same pose and
   camera. Fail an unexplained edge step over 1 px or a reversal while
   the error stays inside its hold band. Compare moving edges with the
   fine sequence to discount true motion. Across a cut compare directly
   to the destination, without reusing old history.
4. **Pressure.** Verify a complete, non-overlapping resident cut, correct
   generation and safe fences. For a forced miss allow a separately
   graded coarse result. Require protected features throughout and
   recovery to target within 8 frames after releasing the injected fault
   with available bandwidth and demand inside the registered limits.
   A degraded run cannot earn a full-quality pass.

Keep exact, thresholded and semantic results distinct. A missing oracle
or capture leaves the corresponding claim incomplete.

[Next · Stress the shared boundaries](variants.md)
