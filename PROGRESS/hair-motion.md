# From a tied tail to a moving crowd

[Production target](../docs/architecture/simulation/hair/README.md) · [Four tests](../docs/research/physics/hair/fixtures.md) · [Matrix](matrix.md) · [Milestones](milestones.md)

**Proposal only.** Two [scope questions](scope-review.md) cover guide
physics and visible motion. The surrounding contracts test specific
boundaries. No fixture, implementation, budget or dependency is qualified.

## Proposed sequence

| Stage | Evidence to seek | Existing matrix connections |
| --- | --- | --- |
| M0–M2 | Agree pose ownership, stable guide identity, fixture tracks and tolerances. After boot, separate simulation ticks from preview time. | `CAP-EXE-TIME-001`, `CAP-EXE-TIME-002` |
| M3 | [Inspect a lock and edit an override](../docs/architecture/simulation/hair/authoring.md). Reject a stale edit and retry a preview job. | `CAP-AG-READ-001`, `CAP-AG-EDIT-005`, `CAP-AG-JOB-001` |
| M4 | Cook the scalp binding, rest frames, ties and guide hierarchy. Reject a broken remap and retain the last generation. | `GAP-ASSET-VARIANTS`, `CAP-CONTENT-009`, `GAP-SAVE-SCHEMA` |
| M5 | Run the headless sequence below, including unchanged gameplay across cosmetic settings. | `GAP-PHYS-HAIR`, `CAP-PHYS-CAP-001`, `CAP-SVC-ANIM-002`, `CAP-E2E-RUN-002`, `CAP-VER-REPLAY-001`, `CAP-VER-REPLAY-002` |
| M6 | Reconstruct followers. Compare the GUI and CLI traces and inspect visible contact and history through cuts and simultaneous crowd switches. | `GAP-RENDER-HAIR-MOTION`, `CAP-RENDER-SNAP-002`, `CAP-VER-VIS-001`, `CAP-E2E-RUN-006` |
| M7 | Run [whole-frame comparisons](../docs/research/physics/hair/costs.md). Include cold use, overlap memory, worst switches and unload. | `GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET`, `CAP-PERF-03`, `CAP-PERF-04` |
| M8 | Recover a saved style and any gameplay grip through an asset update and a failed migration. | `CAP-E2E-PROD-001` |

## M5 grows beyond the first solver

1. **A** uses a tail to test root binding, wind and length under a hard
   turn. Add the sprint, stop, scalp coverage, fringe and flyaways.
2. **B** exercises curls and a braid on a deforming collar. Add oriented
   rods, volume and selected guide/self-contact comparisons. Score
   [recovery, crossing and clipping](../docs/research/physics/hair/checks.md).
3. **C and D** separate reset from camera history, then transfer state
   across guide sets before testing rendered pops at M6. Fork
   [save and replay cases](../docs/research/physics/hair/replay.md)
   during motion and contact. Test gameplay coupling separately when declared.
   Try [learned updates](../docs/research/physics/hair/learned.md)
   only against passing, feature-matched controls.

## Decide in the right order

- **Now** review data ownership, clocks, fallback reporting, artist and
  agent parity, authority and failure criteria.
- **Prototype** the cheapest acceptable contact model per style, where
  twist is necessary, how many guides to activate and how long to blend.
- **[Blood](../docs/research/blood-experiment-plan.md)** must establish
  build and ownership (B-01/02), native buffers (B-03), scheduling (B-04),
  schemas (B-05), module lifetime (B-06), capture and device services
  (B-07), numeric behavior and calibrated clocks (B-08) as applicable.
- **Native hardware** must demonstrate CPU and Metal paths independently,
  fences, transfer costs, recovery and memory reclamation before selecting
  a backend. Record [evidence by build and profile](evidence.md).
