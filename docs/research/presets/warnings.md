# A warning must survive only for the right player

[Matched replay](replay.md) · [Authority](../../architecture/simulation/weather.md) · [Player task](../surfaces/readability.md)

**Proposed.** Repeat per tier in native 2D and 3D. Mirror the pad
assignment. Keep the flood event, probes and deadline identical.
At tick 150 require exactly one hit on the correct probe in every
hazard-present arm.

## Visible to the player

Use the [saturation script](../surfaces/cues.md). Fill 1,024 slots at
80. At 90 prove all 128 warning particles and 256 sparks were refused.
Check full and partial dust drops at 120. Repeat with spare capacity
and with optional effects disabled. Hiding only the cosmetic emitter
must preserve the independently reserved warning.

Score every displayed frame after fog, particles, reconstruction and
HUD. Even with no optional effects, require the outlined X and hatching
on the correct pad throughout 90–149 and absent outside that window.
Require ≥32 px and ≥95% of each diagonal at ≥3:1 contrast. Run the full
[muted grayscale test](../surfaces/readability.md) per tier, form,
dimension and tested audience. The safe choice must arrive within
800 ms of displayed onset and before the flood. Require ≥9/10 players
to get ≥9/10 warnings and both quiet trials right in each condition.
Keep the full one-second window within one refresh. Never pool scores.

Delay first display to tick 93 while leaving the flood at 150. At 60 Hz
the lost 50 ms must fail even with a correct recorded tick-90 event.
Measure wall time to the actionable deadline as well as displayed
duration. Delaying both images cannot restore an expired input window.

## Hidden from the player

The protected target is **the flood warning at the pad centre**, including
which side will flood. Give P and Q sight lines longer than 10 m to both
centres. From 90 through 149 test each rule separately under overload.

- **Fog.** Leave both neutral pad surfaces visible. On both rule rays
  use [eight metres of fog](../atmosphere/fixtures.md#concealment-control)
  at 0.10/m (depth 0.8). P must lose permission to know the hazard.
  Give Q a fog exception.
- **Line of sight.** Clear the air. Block P's rays to both pads with
  the same opaque wall, leaving Q's path clear.

Q must still see the sign. Repeat with the cheapest permitted paths.
Compare P with a hazard-absent twin through 149 using fixed noise,
identical camera, blockers and unrelated activity. Require no tell in
final pixels, draw IDs, reflections, shadows, light, HUD, sound, haptics,
picking, accessibility or player events, even via displaced particles.
Keep privileged inspection separate.

Repeat denial only on 110–129. Erase history on 110. Restore only
130–149 with no restarted clock. Score this branch for leakage and
continuity separately from the full-window player task. Inject a leaked
frame and a dropped eligible frame. Require both controls to fail.

Queue a tick-109 contribution and hold it at the last cancellable
boundary through revocation. Require its removal for P and continuity
for Q. Include deferred draws, sound and haptics. Try shared speakers
as well as isolated listeners. Record any already submitted output and
its actual drain time. A residual tell in the protected interval fails
the configuration even if the queue cannot be recalled.

[Next · Change the active plan](switches.md)
