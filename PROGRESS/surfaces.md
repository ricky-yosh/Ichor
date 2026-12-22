# Water, decals and checks before presets

[Shipping target](../docs/architecture/presentation/surfaces/README.md) · [Research](../docs/research/surfaces/README.md) · [Scope review](scope-review.md) · [Matrix](matrix.md)

**Proposed and unverified.** The checks below reuse existing owners.
No fixture, contract, profile or budget is approved by this proposal.

| Stage | Evidence to seek | Matrix connections |
| --- | --- | --- |
| M0–M2 | Review units, boundary ties, IDs and fixtures. After boot test barriers, fixed steps and expiry without drawing. | `CAP-EXE-BARRIER-001`, `CAP-EXE-TIME-001` |
| M3 | Inspect a volume and ordered marks through the CLI. Reject a stale rebind. | `CAP-AG-READ-001`, `CAP-AG-EDIT-005` |
| M4 | Cook shared banks, receiver mappings and coarse cues. Replace a generation, including broken inputs and save compatibility review. | `CAP-CONTENT-009`, `GAP-ASSET-VARIANTS`, `GAP-SAVE-SCHEMA` |
| M5 | Run both [tracks](#scope-checklist) headlessly. Compare forces, event order, moved ownership and replay across generation changes. | `GAP-PHYS-QUERY`, `CAP-PHYS-TRANSFORM-001`, `CAP-VER-REPLAY-001`, `CAP-E2E-RUN-005` |
| M6 | Compare CLI captures with GUI views, graph order, masks, history resets and visual fallbacks. | `CAP-RENDER-SNAP-002`, `CAP-RENDER-GRAPH-002`, `CAP-RENDER-AA-001`, `CAP-RENDER-AA-002`, `CAP-RENDER-CAPTURE-001`, `CAP-VER-VIS-001`, `CAP-VER-VIS-002`, `CAP-VER-VIS-003` |
| M7 | Price the [individual passes](../docs/research/surfaces/costs.md) and [combined switch](../docs/research/surfaces/quality.md#combined-stress-test) on real devices. | `GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET`, `CAP-PERF-03`, `CAP-PERF-04`, `CAP-PERF-06` |
| M8 | Reopen a packaged world after eviction, a supported update and failed migration. | `GAP-STREAM`, `CAP-E2E-PROD-001` |

## Scope checklist

- [ ] `GAP-RUN-WATER` · [A](../docs/research/surfaces/shoreline.md) checks
  dry, wading and swim ticks, forces and missing neighbour data.
- [ ] `GAP-RENDER-WATER` · [A visuals](../docs/research/surfaces/shore-checks.md)
  grow from a masked bank through [river and ocean variants](../docs/research/surfaces/variants.md).
  Check fog, reflection, transitions and observer permissions.
- [ ] `GAP-RENDER-DECALS` · [B](../docs/research/surfaces/marks.md)
  compares static projections with moving and deforming attachments.
  Check [return and overload](../docs/research/surfaces/mark-checks.md)
  in 2D and 3D against `GAP-RENDER-LOD` and `GAP-RENDER-STREAM`.

## Checks before presets

The [four designs](../docs/research/surfaces/audit.md) close the planning
gaps in `37f044f`. These execution checks remain open for the
[three preview presets](presets.md).

- [ ] **Workloads.** Review [devices](../docs/research/surfaces/devices.md)
  and preregister the [floodgate](../docs/research/surfaces/combined.md)
  under `GAP-PERF-WORKLOAD`. Apply P1.4a before M7. For `GAP-PERF-BUDGET`
  retain total timings, peak backing, latency and variance with
  `CAP-PERF-01` and `CAP-PERF-02` alongside the M7 checks above.
- [ ] **Particle systems.** For `GAP-RENDER-PARTICLES` follow the
  [emitter checks](../docs/research/rendering-simulation/particles.md#proposed-checks).
  Use `CAP-AG-EDIT-005` for stale edits, `CAP-VER-REPLAY-001` for outcomes
  and `CAP-RENDER-CAPTURE-001` for matched M6 views. Measure M7 overdraw
  and frame costs separately from warning recognition.
- [ ] **Warnings.** M5 checks hits via `CAP-VER-REPLAY-001` and event
  identity alongside `CAP-E2E-RUN-004`. For `GAP-RENDER-CUES` exercise [overload](../docs/research/surfaces/cues.md)
  and [readability](../docs/research/surfaces/readability.md) in M6.
  Repeat on actual displays at M7.
- [ ] **Lighting.** At M6 run the [light checks](../docs/research/surfaces/light-checks.md)
  for `GAP-RENDER-2D` and `GAP-RENDER-3D`. Map [history resets](../docs/architecture/presentation/rendering-design.md#testable-contracts)
  to `CAP-RENDER-AA-001` and pinned captures to `CAP-RENDER-CAPTURE-001`.
  Use `CAP-RENDER-AA-002` only for a configured reconstruction fallback
  and its diagnostic when optional support is removed.
- [ ] **Passage.** M5 compares [routes](../docs/research/surfaces/rubble.md)
  with `GAP-RUN-RUBBLE`, `GAP-PHYS-BODIES` and `CAP-PHYS-OBS-001`.
  M6 checks [visible openings](../docs/research/surfaces/openings.md)
  under `GAP-RENDER-RUBBLE` and `GAP-RENDER-LOD` using the
  [destruction captures](destruction.md#m6-visible-rubble). M8 repeats after streaming
  and restore for `GAP-STREAM` and applicable `GAP-NAV` profiles.

Review source claims and arithmetic now. [Blood probes](../docs/research/blood-experiment-plan.md)
cover build and ownership (B-01/02), applicable ABI, scheduling, schemas
and lifetime (B-03–06), surfaces and I/O (B-07), numerics and clocks
(B-08). Prototype wave spectra, view cost, binding remaps and cue capacity.
Qualify native shader support, counters, memory and [profile results](evidence.md)
separately.
