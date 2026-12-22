# Visibility and geometry evidence sequence

[Shipping target](../docs/architecture/presentation/geometry/README.md) · [Alternatives](../docs/research/geometry/README.md) · [Scope questions](scope-review.md) · [Matrix](matrix.md)

**Proposed and unverified.** Three M6 questions extend the existing
2D, 3D, camera and streaming scope. No approved contract, implementation,
fixture registration, profile or device result is implied.

## Milestones

| Stage | Evidence to seek | Related matrix entries |
| --- | --- | --- |
| M0–M2 | Review [controls](../docs/research/geometry/fixtures.md), bounds, units and clocks. Pin routes and tolerances before running. | `CAP-EXE-TIME-001` |
| M3 | Inspect a view and level decision at one revision. Reject a stale threshold edit atomically. | `CAP-AG-READ-001`, `CAP-AG-EDIT-005` |
| M4 | Cook conventional variants and fallbacks. Reject invalid seams and broken generation swaps. | `GAP-ASSET-VARIANTS`, `CAP-CONTENT-009` |
| M5 | Replay without presentation. Preserve gameplay events and test leased generation adoption. | `CAP-VER-REPLAY-001`, `CAP-E2E-RUN-005` |
| M6 | Capture authorized views, graph costs, variants and resets. Identify the [first visual difference](../docs/research/geometry/checks.md). | `CAP-RENDER-SNAP-002`, `CAP-RENDER-GRAPH-002`, `CAP-RENDER-SHADER-001`, `CAP-RENDER-AA-001`, `CAP-RENDER-CAPTURE-001`, `CAP-VER-VIS-001`, `CAP-VER-VIS-002`, `CAP-VER-VIS-003` |
| M7 | Compare [full frames, stalls and residency](../docs/research/geometry/costs.md) on named devices. | `GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET`, `CAP-PERF-03`, `CAP-PERF-04`, `CAP-PERF-06` |
| M8 | Test packaged fallback, update recovery and [region handoff](../docs/architecture/presentation/geometry/streaming.md) when supported. | `GAP-WORLD`, `GAP-STREAM`, `CAP-E2E-PROD-001` |

## M6 checklist

- [ ] `GAP-RENDER-VISIBILITY` — [street](../docs/research/geometry/street.md)
  and [native 2D controls](../docs/research/geometry/variants.md) with
  exhaustive submission, off-camera contributors and moving occluders.
  Include the [seam fault](../docs/research/presets/tile-switch.md) and
  [pass replacements](../docs/architecture/presentation/rendering-design.md#replacing-one-pass)
  under `CAP-RENDER-GRAPH-001`. Reuse `GAP-RENDER-2D` and `GAP-RENDER-CAM`.
- [ ] `GAP-RENDER-LOD` — [ridge and plane](../docs/research/geometry/ridge.md)
  with instancing, thresholds and impostors. Exercise independent
  character transitions under `GAP-RENDER-3D` and `GAP-RENDER-HAIR-MOTION`.
- [ ] `GAP-RENDER-VIRTUAL` — [gallery](../docs/research/geometry/flight.md)
  with conventional, resident and optionally paged products.
  Reuse `GAP-RENDER-STREAM`. A resident pass leaves paging open.

Review sources and arithmetic now. [Blood B-01–08](../docs/research/blood-experiment-plan.md)
and [native probes](../docs/research/geometry/devices.md) gate execution.
Record measured claims [by profile](evidence.md).
