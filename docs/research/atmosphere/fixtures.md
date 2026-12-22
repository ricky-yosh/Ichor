# Three atmosphere comparisons

[Tradeoffs](README.md) · [Rendering contract](../../architecture/presentation/rendering-design.md#testable-contracts) · [Costs](costs.md)

**Proposed fixtures and thresholds.** No assets, reference captures or
runs are registered. The three scenes share a procedure.

1. [Valley](valley.md) — distinguish sun, sky fill and air along the view ray.
2. [Doorway](doorway.md) — move a lamp behind glass and cut the camera.
3. [Front](front.md) — follow one moving field across sky and ground.

Use the [primitive recipe and manifest](inputs.md). Pin run settings
and build. Use metres, Y up, +Z forward,
seed `0x1C40_2026`, ticks 0–599 at 60 Hz. Render a fixed 16:9 view
with 60° vertical field of view. Lock exposure, scale, white balance,
post-processing and jitter sequence across each pair. Vary one factor
at a time. Compare history off, on and the full presentation stack.

## Concealment control

Test the [game rule](../../architecture/simulation/weather.md) in the
doorway with an unobstructed sight line. An observer at z = 0 looks
toward an enemy at z = 11 m. Integrate a constant field over z = 2–10 m.
At each tick apply edits and poses first. Hide at optical depth ≥0.7,
reveal below 0.5 and otherwise retain the prior state. Opaque blockers
override both observers. Change extinction from 0.05 to 0.10, then
0.075 and back to 0.05 per metre on ticks 0, 120,
240 and 360. Require visible, hidden, still hidden, visible. Give a
second observer at the same point a fog-only exception.

- At 0.10 per metre start visible at z = 6. Step the observer to
  z = 3, 5 and 5.1 m on successive ticks. Expect optical depths
  0.70, 0.50 and 0.49, hence hidden, hidden and visible. Use exact
  centimetre inputs and a rational reference at equality. Return to
  z = 5. A visible observer must stay visible at 0.50.
- With clear air and both observers at z = 0, close an opaque door
  at z = 5. Block detection and targeting for both. Slide the edge
  across the sight line. Restore both as soon as the ray clears.

Repeat in native 2D with one-metre tiles. Replay from tick 239.
Compare per-tick decisions, targeting, events and state hashes
in `none`, `null` and rendered runs, including quality switches and
disabled visual fog. Any mismatch fails.

From a hidden start compare enemy-present and absent twins with identical
inputs. Fail any unauthorized draw, shadow, reflection, history trail,
particle cue, marker, picking result or protected network payload.
At the fog threshold check immediate removal from view and history.
The exempt observer must retain access. A missing control is incomplete.

[Next · Compare terrain](valley.md)
