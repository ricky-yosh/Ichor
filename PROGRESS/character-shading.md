# From a lit portrait to a crowd

[Production target](../docs/architecture/presentation/character-shading/README.md) · [Tradeoffs](../docs/research/character-shading/README.md) · [Scope review](scope-review.md) · [Matrix](matrix.md)

**Planned, unverified.** Two M6 scope candidates cover hair appearance
and skin transport. Existing owner checks cover machinery such as capture,
history and timing. They cannot establish that a face looks convincing.
No fixture, preset, renderer, device or threshold is approved.

## Evidence sequence

| Stage | Proposed work | Matrix connections |
| --- | --- | --- |
| M0–M2 | Review material semantics, authoring scale, [shots](../docs/research/character-shading/fixtures.md), comparison rules and device tiers. After boot pin replay ticks. | `CAP-EXE-TIME-001` |
| M3 | Inspect a material at one revision. Reject a stale edit without partial change. | `CAP-AG-READ-001`, `CAP-AG-EDIT-005` |
| M4 | Cook variants. Corrupt a map, then replace one valid product while the previous generation is pinned. | `GAP-ASSET-VARIANTS`, `CAP-CONTENT-009` |
| M5 | Record poses, including discontinuities, from the [hair motion sequence](hair-motion.md). Keep one transform authority. | `CAP-SVC-ANIM-002`, `GAP-PHYS-HAIR` |
| M6 | Run the comparisons below and reproduce a CLI edit and capture from the GUI. | `CAP-RENDER-SNAP-002`, `CAP-RENDER-GRAPH-002`, `CAP-RENDER-SHADER-001`, `CAP-RENDER-SHADER-002`, `CAP-RENDER-CAPTURE-001`, `CAP-VER-VIS-001`, `CAP-VER-VIS-002`, `CAP-VER-VIS-003` |
| M7 | Price [integrated frames](../docs/research/character-shading/costs.md), switches, pressure and unload on each required device. | `GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET`, `CAP-PERF-03`, `CAP-PERF-04` |
| M8 | Verify packaged fallback assets after update and failed migration. Document exclusions by release profile. | `CAP-E2E-PROD-001` |

## M6 review checklist

- [ ] Establish a lit portrait and crowd with cards, local skin and no
  temporal dependency. Exercise unavailable variants and missing inputs.
- [ ] `GAP-RENDER-HAIR-SHADING` — isolate fiber response, self-shadowing
  and strand visibility. Force capacity and moving-edge failures.
- [ ] `GAP-RENDER-SKIN` — compare diffusion, transmission and crop
  controls across tones. Test hidden surfaces and a blocked ear.
- [ ] In the [same dialogue frames](../docs/research/character-shading/checks.md#dialogue-under-one-light)
  compare face, hair and reflective metal armor at one exposure under
  the same moving key. Check `GAP-RENDER-3D` reflections and depth order
  alongside both material checks. Retain separate region results.
- [ ] Qualify the dialogue close-up separately. Require wisps, highlight
  motion, pale-hair multiple scattering, shadows on hair and skin, and
  continuity as lit skin leaves view or becomes occluded. A cheaper crowd
  pass cannot clear this comparison.
- [ ] Combine both paths over [all visual checks](../docs/research/character-shading/checks.md).
  Include `GAP-RENDER-HAIR-MOTION` transitions, `CAP-RENDER-AA-001`
  history invalidation and `CAP-RENDER-AA-002` fallback.

[Blood](../docs/research/blood-experiment-plan.md) must establish build and
ownership (B-01/02), applicable native ABI, scheduling, schemas and module
lifetime (B-03–06), viewport and capture (B-07), precision and calibrated
measurements (B-08). Only [device trials](../docs/research/character-shading/devices.md)
can qualify exact shader paths and budgets. Register the [evidence](evidence.md)
before reconsidering presets.
