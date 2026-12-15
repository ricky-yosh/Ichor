# A · Where the flat lake stops being enough

[Crossing](shoreline.md) · [Capture controls](controls.md) · [Water field](../../architecture/simulation/water.md)

**Proposed extensions of A.** Change one condition at a time.
Pin each trace before timing. On the last old and first new frames of
every change, including each eye, mask the moving bank, confluence,
channel edges, tunnel mouth, waterfall caps, ocean ring or sprite split
as applicable. Require correct medium and receiver IDs, no missing
coverage, edges within one output pixel and [transition limits](../atmosphere/scoring.md)
against the matched reference. A still-water pass qualifies only that case.

| Change | Independent check |
| --- | --- |
| Tide | Raise the level linearly by 0.5 m over 60 ticks and lower it again. At the held cube compare displaced volume with the clipped height times 1 m². Restore halfway. Require the same next force and phase. |
| River into a lake | Bend a sloped ribbon into a level reach with a shared seam and a still inlet. Prescribe centreline flow of 2 m/s along the tangent and zero in the inlet. Probe both banks and the join. Require continuous level, correct current and a single winner. |
| Overlap and speed | Cross a higher-priority channel one metre wide between two dry endpoints 4 m apart in one step. Expect one entry and exit in order. Repeat with a wet base beneath it and tied priorities. Require the lowest ID over the overlap. Compare time-weighted impulses against the split path. |
| Vertical separation | Place a sealed dry tunnel under the river and a waterfall between two basins. Check eye and body probes on either side of each cap. No underwater tint in the tunnel or swimming in a decorative sheet. |
| Open sea | Cross a mesh ring, then shift the origin by 64 m. At fixed world probes compare displacement, normals and foam history against the same unshifted wave phases. Mask the horizon for cracks and shimmer. Repeat with a second camera. |
| Native XY | Reuse the section and swim ticks with a split sprite. Check a continuous snapped edge, layer order, current cues and fixed HUD. Repeat with top-down depth tiles and an island hole. |

[Next · Compare per-pass cost](costs.md)
