# From one break to a persistent collapse

[Architecture](../docs/architecture/simulation/destruction/README.md) · [Three reference scenes](../docs/research/rendering-simulation/destruction-scenes.md) · [Matrix](matrix.md) · [Milestones](milestones.md)

**Proposed, unverified.** Three [scope questions](scope-review.md#simulation-and-devices)
cover new behavior. The existing rows below test their boundaries.
No fixture, threshold, provider, milestone change or contract is approved.

## Proposed order within existing milestones

| Stage | Evidence to seek | Matrix connections |
| --- | --- | --- |
| M0–M2 | Specify reference outcomes, dimensions, IDs and timing. After a qualified boot, reject stale revisions and live observations headlessly. | `CAP-ECS-MUT-002`, `CAP-ECS-OBS-001` |
| M3 | [Inspect, plan and edit](../docs/architecture/simulation/destruction/authoring.md) a support override. Retry an edit and a preview job. Reject stale plans. | `CAP-AG-READ-001`, `CAP-AG-EDIT-005`, `CAP-SES-RETRY-006`, `CAP-AG-JOB-001` |
| M4 | Cook variants and retain mappings. Try a changed asset, failed adoption and a save migration plan. | `GAP-ASSET-VARIANTS`, `CAP-CONTENT-009`, `GAP-SAVE-SCHEMA` |
| M5 | Run the simulation sequence below. Check query visibility, checkpoint compatibility, event identity and the first divergent tick. | `GAP-PHYS-BODIES`, `CAP-PHYS-OBS-001`, `CAP-PHYS-SNAPSHOT-001`, `CAP-VER-REPLAY-001`, `CAP-VER-REPLAY-002`, `CAP-E2E-RUN-004` |
| M6 | Compare CLI and artist observations, collision overlays and [visible breaks](#m6-visible-rubble) with effects on and off. | `GAP-RENDER-RUBBLE`, `CAP-RENDER-SNAP-002`, `CAP-RENDER-CAPTURE-001`, `CAP-VER-VIS-001`, `CAP-VER-VIS-002`, `CAP-VER-VIS-003`, `CAP-E2E-RUN-006` |
| M7 | Run [impact, streaming and accumulation comparisons](../docs/research/rendering-simulation/destruction-costs.md) separately per dimension, adapter and target profile. | `GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET`, `CAP-PERF-03`, `GAP-PROFILE-DESKTOP`, `GAP-PROFILE-HEADLESS` |
| M8 | Recover the district through an update, failed migration and re-entry. Verify navigation and streaming for the selected profile. | `GAP-NAV`, `GAP-STREAM`, `CAP-E2E-PROD-001` |

## M5 simulation sequence

1. **Wall.** An optional crate smoke test exercises one collision swap.
   Then pass the native 2D wall, including crack, opening and reload.
2. **Gallery.** Exercise progressive bonds, a delayed overload, a stable
   control and secondary breakup. Compare load models under `GAP-PHYS-SUPPORT`.
3. **New geometry.** Under `GAP-PHYS-FRACTURE`, repeat the wall off-seam.
   Cut a surviving 3D beam twice, check caps, mass, remaining support,
   collision and restore. Include failed and late jobs in both dimensions.
4. **District.** Under `GAP-RUN-RUBBLE`, start with two blockers and a
   delayed planner. Expand to four cells, compaction, wake, eviction and
   [repeated collapses at capacity](../docs/research/rendering-simulation/destruction-scenes.md#can-the-world-keep-accumulating-rubble).
   Reuse [continuity checks](../docs/architecture/simulation/destruction/continuity.md)
   at every step. Add late join and correction separately under
   `GAP-NET-SCHEMA` and `CAP-E2E-RUN-003` where requested.

## M6 visible rubble

Replay [A, B and C](../docs/research/rendering-simulation/destruction-scenes.md)
from the M5 observations. For `GAP-RENDER-RUBBLE` apply the [visible
opening checks](../docs/research/surfaces/openings.md) to fine and
simplified views, including the first switch and restored frames.

- [ ] **Wall.** A crack leaves the route closed. The 1.5-tile opening
  must look passable for the one-tile actor only. Recompute clearance
  after each further cut and check both directions.
- [ ] **Gallery.** Match the visible deck to the committed cluster poses.
  Catch premature release between waves and missing pieces after landing.
- [ ] **District.** In 2D and 3D show the surviving blocker after partial
  clearance, including after compaction and reload. After full clearance
  show the open gap and pending guidance until the current route arrives.

Use [RENDER-CAPTURE-001](../docs/architecture/presentation/rendering-design.md#testable-contracts)
to pin the same snapshot and frame sequence per variant. Under
[VER-VIS-001–003](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
retain camera, tick, versions, history and comparison policy, first
differing frame and diff. Report exact IDs, thresholded silhouettes
and semantic passage separately. Any false opening or closure fails
even with matching overlays or a passing headless replay.

## What still needs evidence?

- **[Blood](../docs/research/blood-experiment-plan.md).** B-01 build,
  B-02 ownership, B-03 native buffers and callbacks, B-04 scheduling,
  B-05 schemas, B-06 module lifecycle, B-07 storage, surfaces and
  transport, B-08 numeric replay and calibrated timing as applicable.
- **Native GPU.** Measure Metal uploads, synchronization, overdraw,
  residency, device recovery and readback before moving work to compute.
  Keep a headless CPU path. No GPU timing follows from a solver benchmark.
- **Prototypes.** Decide supported cut classes, load fidelity, proxy error,
  navigation ownership, replay tier and network budgets from paired scenes.
  Record [profile-specific results](evidence.md) before promotion.
