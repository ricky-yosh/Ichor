# Playable preview presets

[Design](../docs/architecture/presentation/presets/README.md) · [Trials](../docs/research/presets/README.md) · [Scope](scope-review.md) · [Matrix](matrix.md)

**Proposed, unverified.** `GAP-RENDER-PRESETS` tracks the cross-system
decision without adding an acceptance contract. These steps reuse
existing checks where they apply.

- [ ] **M0–M2** Review the [3D](../docs/architecture/presentation/presets/matrix.md)
  and [native 2D](../docs/architecture/presentation/presets/native-2d.md)
  settings, resolve example requests on paper and pin gameplay inputs.
  After boot check fixed ticks and barriers with `CAP-EXE-TIME-001`.
- [ ] **M3–M4** Prototype [inspection](../docs/architecture/presentation/presets/inspection.md)
  and [refusal](../docs/research/presets/negotiation.md) for agents and
  people. Pin variants and product generations. Use `CAP-AG-READ-001`,
  `CAP-SES-READ-003`, `GAP-ASSET-VARIANTS` and `CAP-CONTENT-009`.
- [ ] **M5** Compare [matched actions](../docs/research/presets/replay.md)
  and committed outcomes with `CAP-VER-REPLAY-001`, `CAP-E2E-RUN-004`,
  `GAP-RUN-WATER` and `GAP-RUN-WEATHER`.
- [ ] **M6** Check [workspace restart and one-off Final](../docs/architecture/presentation/presets/inspection.md#workspace-restart-and-one-off-final).
  Compare the active plan in both clients, then test
  [overload and concealment](../docs/research/presets/warnings.md) and
  [all switch directions](../docs/research/presets/switches.md). Apply
  [surface checks](surfaces.md#checks-before-presets), `CAP-E2E-RUN-006`,
  `CAP-RENDER-SHADER-001` and `CAP-VER-VIS-002`. Separate history resets
  (`CAP-RENDER-AA-001`) from reconstruction fallback (`CAP-RENDER-AA-002`).
- [ ] **M7** Approve [workloads and limits](../docs/research/presets/measurement.md)
  at [P1.4a](../docs/architecture/decision-queue.md) first. Measure
  `GAP-PERF-WORKLOAD` and `GAP-PERF-BUDGET` with `CAP-PERF-01` through
  `CAP-PERF-06`. Compare [Final and package](../docs/research/presets/targets.md)
  under `CAP-QUAL-02`. Review evidence at P1.4b.
- [ ] **M8** Repeat after packaged restore and eviction with `GAP-STREAM`
  and applicable `GAP-NAV`. Check player permissions and route clearance.

[Blood probes](../docs/research/blood-experiment-plan.md) still gate
build, ownership, ABI, scheduling, schemas, resources, surfaces, I/O
and clocks as applicable. Prototype atomic swaps and player recognition.
Only native runs can establish support, startup advantage or memory fit.

[Next · Record actual results](evidence.md)
