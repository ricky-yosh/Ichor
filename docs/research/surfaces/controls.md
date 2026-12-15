# Common controls for A and B

[Shore](shoreline.md) · [Gate](marks.md) · [Costs](costs.md)

**Proposed.** Inherit [streaming controls](../streaming/fixtures.md)
and [capture provenance](../../architecture/tooling/verification-design.md).
Use 600 ticks at 60 Hz, one frame per tick, extending both arms through
any holds and final retirement. Repeat the semantic trace with rendering
disabled. Compare scoped state hashes, persistent IDs and ordered events
at matched steps across restore and preview changes. Log world tick,
step, branch, water or mark revision, view and actual publication frame.

## Distinguish accuracy from a good handoff

1. Generate expected coverage and material values independently from
   geometry and event inputs. Use an all-resident, full-detail run to
   detect content loss. Also force the intended coarse and fine paths
   with preloaded products at the same steps to isolate streaming errors.
2. Capture every frame, especially the last old and first new frames at
   each event. Record pre-filter sample ownership, scene-linear Rec.709
   D65 colour before exposure and final display output at 1920 × 1080.
   Fix render scale at 1, exposure, sample pattern, AA, jitter sequence
   and reconstruction per pair. Use float captures for analytic values.
   Compare subpixel edge positions in output pixels at half coverage.
   Score flat interiors away from filter support.
3. Apply [reference convergence, transition and reset checks](../atmosphere/scoring.md)
   on moving masks. Compare the change in residual against full detail
   for continuous surfaces. At a cut use the matching fresh destination.
   Save the first failure, worst frame, masks and reset reason.

Require positive coverage for each expected witness region and an actual
handoff for each claimed transition. Missing controls or inconclusive
calibration are incomplete. A candidate omitting expected content fails.
Use timed runs without diagnostic views or synchronous readbacks.

[Next · Trace costs](costs.md)
