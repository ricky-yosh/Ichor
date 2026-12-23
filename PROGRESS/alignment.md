# Architecture alignment · 22 December 2026

Start with the [accepted directions](decisions.md#approved-decisions).
Follow the [module map](../docs/architecture/dependencies.md) to a
contract owner. Use the [matrix](matrix.md) for its primary milestone
and the [cross-stage checks](milestones.md#cross-stage-checks) for repeats.
This review covered proposed checks. The [implementation references](implementation.md)
show current source paths. The [work log](work.md) records subsequent local runs.

## Where the prior plan left gaps

The audit starts at `5b79644`. The [creator commitments](creator-workflows.md)
landed in `157eea7`. [Live pause](../docs/decisions-made/engine-control.md#pausing-a-live-world)
followed in `5b79644`. The linked owners now cover these cases.

| Earlier ambiguity | Follow the check |
| --- | --- |
| Another client still holds the incorrect target | [Correct across clients](../docs/architecture/tooling/point-and-tell.md#floor-to-railing) and [recover the right writer](../docs/architecture/tooling/client-authority.md) |
| Trial work finishes after discard, revocation or restart | [Isolate play and resolve acceptance](../docs/architecture/tooling/playable-previews.md) |
| Saving a new ending succeeds but the game plays the old one | [Interrupt cooking and inspect both pins](../docs/architecture/tooling/song-and-level.md) |
| The next tick fails after an accepted live edit | [Check the last confirmed state](../docs/architecture/runtime/step-recovery.md) and [the visible door](../docs/architecture/tooling/canvas-events.md#accepted-cli-edit-observed-by-gui) |
| Controls or cues outlive their context | [Hold through focus changes](../docs/architecture/simulation/input.md#who-owns-a-held-press) and [trace missing output](../docs/architecture/simulation/audio.md#trace-a-missing-sound) |
| A post-process swap hides coupling elsewhere | [Replace scene passes](../docs/architecture/presentation/rendering-design.md#replacing-one-pass) and [switch native 2D at a seam](../docs/research/presets/tile-switch.md) |
| Individually valid code, assets and saves fail together | [Pair a build, check release contents and recover progress](../docs/architecture/delivery/release-trace.md) |

## Evidence limits

- [Documentation tests](README.md#reproduce-the-inventory-and-matrix)
  exercise the registry and generated view. The [reporting checks](coverage.md#report-scope-by-revision)
  cover contract comparisons and disclosure limits. Neither tests a game.
- The [transform study](../docs/research/engine-protocol/transforms/proxy/README.md)
  includes a C++ proxy and recorded Linux samples. Recomputing summaries
  cannot qualify an Ichor protocol. [The protocol and locomotion studies](decisions.md#pending-decisions)
  still need reviewed assertions before promotion.
- [M0](milestones.md#dependency-dag) needs a first scene and intended
  device, scoped P0 review, fixture oracles and approval bound to the
  manifest. No compiler run is needed for that review. [Blood](decisions.md#blood-qualification-gates),
  live editor, listening and hardware results need separate evidence.

[Next · Review the first scene](../docs/open-questions/scope/first-game.md)
