# Playable preview presets

[Design](../docs/architecture/presentation/presets/README.md) · [Trials](../docs/research/presets/README.md) · [Scope](scope-review.md) · [Matrix](matrix.md)

[Workspace and gameplay policy](../docs/architecture/presentation/presets/README.md)
is agreed. [SES-PREVIEW-023](../docs/architecture/tooling/session-design.md#testable-contract-ids)
covers preference isolation. `GAP-RENDER-PRESETS` keeps the resolver
and activation choices open. All checks below remain unverified.

- [ ] **M0–M2** Review the [3D](../docs/architecture/presentation/presets/matrix.md)
  and [native 2D](../docs/architecture/presentation/presets/native-2d.md)
  proposals. Trace [precedence and Final refusal](../docs/architecture/presentation/presets/resolution.md) on paper and pin gameplay inputs.
  After boot check fixed ticks and barriers with `CAP-EXE-TIME-001`.
- [ ] **M3–M4** Check [workspace persistence headlessly](../docs/architecture/presentation/presets/inspection.md#workspace-selection)
  and [refusal](../docs/research/presets/negotiation.md) for agents and
  people. Check discovery and CLI parity (`CAP-AG-DISC-001`,
  `CAP-AG-DISC-004`) and stale choices (`CAP-SES-CONFLICT-005`).
  Pin scene inputs with `CAP-AG-READ-001` and `CAP-SES-READ-003`,
  then variants and generations with `GAP-ASSET-VARIANTS` and
  `CAP-CONTENT-009`.
- [ ] **M5** Compare [matched actions](../docs/research/presets/replay.md)
  and committed outcomes with `CAP-VER-REPLAY-001`, `CAP-E2E-RUN-004`,
  `GAP-RUN-WATER` and `GAP-RUN-WEATHER`.
- [ ] **M6** Repeat `CAP-SES-PREVIEW-023` with the [editor and one-off Final](../docs/architecture/presentation/presets/inspection.md#workspace-restart-and-one-off-final).
  Check [layout and graphics isolation](../docs/architecture/presentation/presets/inspection.md#layout-and-graphics-isolation)
  with `CAP-GUI-UX-008`.
  Compare the active plan in both clients, then test
  [overload and concealment](../docs/research/presets/warnings.md) and
  [all switch directions](../docs/research/presets/switches.md), including
  [2D tile order, anchors and cache faults](../docs/research/presets/tile-switch.md).
  Check [controller continuity across restart and recovery](../docs/research/presets/switches.md#exercise-the-boundary)
  for profiles in the locomotion trial. Apply
  [surface checks](surfaces.md#checks-before-presets), `CAP-E2E-RUN-006`,
  `CAP-RENDER-SHADER-001`, `CAP-RENDER-CAPTURE-001` and
  `CAP-VER-VIS-001` and `CAP-VER-VIS-002` for provenance and diffs. Separate history resets
  (`CAP-RENDER-AA-001`) from reconstruction fallback (`CAP-RENDER-AA-002`).
- [ ] **M7** Approve [workloads and limits](../docs/research/presets/measurement.md)
  at [P1.4a](../docs/architecture/decision-queue.md) first. Measure
  `GAP-PERF-WORKLOAD` and `GAP-PERF-BUDGET` with `CAP-PERF-01` through
  `CAP-PERF-06`. Check [export isolation](../docs/architecture/delivery/distribution.md#export-contracts)
  for saved and one-off choices under `CAP-EXPORT-003`. Compare [Final and package](../docs/research/presets/targets.md)
  under `CAP-QUAL-02`. Review evidence at P1.4b.
- [ ] **M8** Repeat after packaged restore and eviction with `GAP-STREAM`
  and applicable `GAP-NAV`. Check player permissions and route clearance.

[Blood probes](../docs/research/blood-experiment-plan.md) still gate
build, ownership, ABI, scheduling, schemas, resources, surfaces, I/O
and clocks as applicable. Prototype atomic swaps and player recognition.
Only native runs can establish support, startup advantage or memory fit.

[Next · Record actual results](evidence.md)
