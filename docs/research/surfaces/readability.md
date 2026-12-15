# Can the player choose the safe pad?

[Overload](cues.md) · [Capture rules](controls.md) · [Costs](measurement.md)

**Proposed tests.** A spawn count proves neither visibility nor meaning.
Require both checks for the tested display, input and audience.

## Every displayed frame

Derive the expected pad and stroke masks from the script and camera.
Keep the X in both forms. Score the final SDR image after fog, particles,
reconstruction and HUD. For every eligible frame 90–149 require one
correct sign, at least 32 output pixels across, at least 95% of each
diagonal's core covered with ≥3:1 contrast against its backing. Measure
`(Ylight + 0.05)/(Ydark + 0.05)` using adjacent linearized sRGB samples.
No target may be marked before 90, after 149 or on the wrong side.
Record the first bad frame, event, active path and drop reason.

In separate forks on 110–129 hide the emitter with the pad still
visible, occlude the pad or revoke permission. Keep the sign in the
first case. Respect [per-view visibility](combined-checks.md) in the
others. At 130 show only the remaining interval. Reject a one-frame gap,
wrong-side sign or stale ghost inserted in control captures.

## Recognition trial

In a prototype recruit ten players per tested audience. Teach them
to choose the unmarked pad and hold if neither is marked. Use separate
practice trials. Randomize the lead-in before tick 0 and balance
order without naming the rendering method. Keep warning and flood at
90 and 150, 1,000 ms apart. For each dimension and each rich and fallback
form, give each player five left, five right and two quiet trials.
Vary the pad independently of camera motion and other cues. Mute audio,
use grayscale and keep the same input mapping.

Timestamp the first left or right input from actual display onset.
Report display delay for both events. Fail if the displayed interval
differs from 1,000 ms by more than one 60 Hz refresh or loses a cue frame.
Score correct choices within 800 ms and strictly before the flood.
Use the same hidden start and a full 1,000 ms no-input window on quiet
trials. Early, late, wrong or missing warning responses fail that trial.
Require at least nine of ten players in **each** condition to score
≥9/10 warnings and both quiet trials. Publish side bias, misses and
p50/p95 response times. This screens recognition. It cannot certify
accessibility.

[Next · Check lighting](light-room.md)
