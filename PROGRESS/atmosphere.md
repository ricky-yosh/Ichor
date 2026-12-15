# Atmosphere from the game rule to a shipping frame

[Production target](../docs/architecture/presentation/atmosphere/README.md) · [Tradeoffs](../docs/research/atmosphere/README.md) · [Scope review](scope-review.md) · [Matrix](matrix.md)

**Proposed and unverified.** Four scope questions supplement existing
checks for replay, rendering and performance. No acceptance contracts,
approved profiles, measured budgets or backend choices are added.

## Evidence sequence

| Stage | Review or demonstrate | Existing matrix connections |
| --- | --- | --- |
| M0–M2 | Review ownership, units, clocks and [fixture definitions](../docs/research/atmosphere/fixtures.md). After boot distinguish preview scrubbing, pause and fixed steps. | `CAP-EXE-TIME-001` |
| M3 | Inspect one weather revision and edit a front. Reject a stale edit without partial changes. | `CAP-AG-READ-001`, `CAP-AG-EDIT-005` |
| M4 | Cook matched layers and volumes. Change one source, reject a broken mask and retain pinned products. | `GAP-ASSET-VARIANTS`, `CAP-CONTENT-009` |
| M5 | Save and replay an observer crossing the concealment threshold without a renderer. Test network interest only where supported. | `CAP-VER-REPLAY-001`, `CAP-VER-REPLAY-002`, `GAP-NET-SCHEMA` |
| M6 | Compare the same CLI and GUI replay, views, graph, resets, fallback and [first visual failure](../docs/research/atmosphere/scoring.md). | `CAP-E2E-RUN-006`, `CAP-RENDER-SNAP-002`, `CAP-RENDER-GRAPH-002`, `CAP-RENDER-AA-001`, `CAP-RENDER-AA-002`, `CAP-VER-VIS-001`, `CAP-VER-VIS-002` |
| M7 | Test [device costs](../docs/research/atmosphere/costs.md), overlap and unload. | `GAP-PERF-BUDGET`, `CAP-PERF-03`, `CAP-PERF-04`, `CAP-PERF-06` |
| M8 | Recover packaged weather and visibility state after update and failed migration. | `CAP-E2E-PROD-001` |

## Scope checklist

- [ ] `GAP-RUN-WEATHER` — run the [observer control](../docs/research/atmosphere/fixtures.md#concealment-control)
  in M5. Repeat in M6 with visual fog disabled, two views and native
  2D layers under `GAP-RENDER-2D`.
- [ ] `GAP-RENDER-SKY` — [A](../docs/research/atmosphere/valley.md) compares
  coupled sunlight, sky fill and distant contrast across time of day.
- [ ] `GAP-RENDER-FOG` — [B](../docs/research/atmosphere/doorway.md) grows
  from analytic depth to shadowed shafts, glass, particles and HUD isolation.
- [ ] `GAP-RENDER-CLOUDS` — [C](../docs/research/atmosphere/front.md)
  progresses from moving layers to evolving volumes and cloud interiors.
  A ground view cannot qualify traversal.
- [ ] Combine all three in one uninterrupted route. Check cuts, resize,
  pressure, streaming and switches before evaluating preset combinations.

**Now** review source claims, arithmetic and matrix routing.
[Blood probes](../docs/research/blood-experiment-plan.md) must establish
build and ownership (B-01/02), applicable ABI, scheduling, schemas and
module lifetime (B-03–06), viewport and capture (B-07), numeric and
clock behavior (B-08). Native runs must qualify shaders, histories,
fences and target budgets. Record [evidence per profile](evidence.md).
