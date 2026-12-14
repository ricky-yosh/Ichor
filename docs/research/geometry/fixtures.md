# Three routes, three controls

[Recommendation](README.md) · [Visual checks](checks.md) · [Whole-frame costs](costs.md)

**Proposed fixtures only.** Register hashes of source and cooked assets,
units, stable object and feature IDs, poses, seed, tick commands, camera
matrices, lights, masks, sample pattern, passes, capability profile,
memory limits and tolerances before testing. Freeze complete per-frame
transforms. For 3D use metres, +Y up, initial +Z forward, 60° vertical
field of view and 0.1–512 m depth. Use 1920 × 1080 and 600 ticks
numbered 0–599 at 60 Hz. Interpolate route keys linearly except cuts.
Fix simulation and exposure. Render secondary views from the same
snapshot. Keep every route's full trace.

| Control | Question | Hold constant |
| --- | --- | --- |
| Exhaustive submission | Did a rejection lose a visible contribution? | Enumerate authorized objects directly without the index, range, frustum or occlusion skips. Force the same representation per ID and pass, including for objects absent from the tested list. Keep clipping, depth and shading. |
| Finest resident source | Did a detail choice remove or move something important? | Draw the finest compatible source throughout with unlimited range and exhaustive submission. Compare the same pose, lighting and projection. Capture offline in tiles if necessary with identical screen coordinates. |
| Practical conventional | Is it worth shipping? | Tune cells, mesh chains, proxies and instancing on separate runs. Freeze the fastest compliant combination for that device, at matched quality and memory limits. Charge all views and passes. |

Generate the first control's level map independently over the full set
with visibility skips disabled. For paging, freeze the candidate's
residency and cut for the replay, filling absent selections from that
same policy. Validate coverage of the cut separately. Reference captures
can exceed the device budget and never serve as a shipping speed baseline.

1. [Street](street.md) isolates visibility and off-camera contributions.
2. [Ridge and flat field](ridge.md) separate terrain from batching and LOD.
3. [Flight and cut](flight.md) challenge local detail and residency.

[Next · Freeze the masks](masks.md) · [Score every frame](checks.md)
