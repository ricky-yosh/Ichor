# When hair motion fails

[Four scenes](fixtures.md) · [Performance](costs.md)

**Illustrative tolerances, unverified.** Pin these or replacements before
runs. Record maxima, duration, tick, phase, group, guide or follower ID,
contact pair and first failing sample. Missing required observations make
the result incomplete. Do correctness captures separately from timing.

## Shape and contact

- **Attachment and stretch.** Fail on a nonfinite state, a flipped root
  frame under continuous motion, a root farther than 1 mm from its skin
  target, or any segment more than 3% off its rest length. Track whole
  lock length too. Exclude only authored discontinuities from velocity
  comparisons.
- **Clipping.** Use independent swept checks against high-resolution
  posed surfaces with declared strand radius. Check guides and reconstructed
  followers separately, including between substeps and during blends.
  Fail on a missed crossing, over 2 mm penetration once or over 0.5 mm
  for three consecutive ticks. Mask only named attachment zones. Require
  the intended brush within the registered time window. Reject hovering
  more than 3 mm away throughout a required contact.
- **Tangles.** Test nonadjacent segment pairs, including folded portions
  of one guide. Fail an unintended pass-through, an inverted braid marker, a
  curl handedness reversal after release or a collision queue overflow
  that loses a required pair. Check over/under order in the moving braid
  frame. A density image cannot establish this.
- **Drift.** Repeat the no-wind turn and brush ten times from one
  continuous run. Compare the last 60 ticks of each settled interval in
  scalp space to the initial equilibrium in the same pose. Fail on over
  5 mm tip drift, over 1% total length drift or over 10% recovered curl
  radius or pitch error. Check the twist response against a converged
  framed-rod reference.

## A frozen style must fail too

Subtract the no-translation control in scalp space. Measure peak tip lag
through acceleration and overshoot through braking for the tail, moving
fringe and flyaways. Compare each style to a pinned, artist-approved
motion trace. Propose failure beyond 20% peak amplitude error, three
ticks of peak timing error or six ticks of settling delay. Require a
nonzero reference excursion and define settled as 30 consecutive ticks
within 5 mm of equilibrium. A lock that never settles fails.

Check the crop against front and side masks. Fail any newly exposed
protected scalp patch larger than four contiguous pixels at 1080p, a
detached flyaway or a pinned base drifting past the root tolerance.

## Cuts, switches and authority

A camera cut at fixed detail must match the uninterrupted world-space
trace. For a teleport or animation reset, require new roots, valid contact
and invalidated interpolation history on the first destination sample.
Never compare pixels across unrelated camera views.

At a detail change, fork a no-switch control from the same state and use
the **same camera and pose**. At fixed 1080p, compare the change in shared
projected landmarks and silhouette edges against the control's motion.
Fail on a switch-induced jump over 2 px at a visible landmark or over 2 px
at the 95th percentile of the bidirectional silhouette distances. Inspect
every overlap frame and the first frame after retirement at playback speed
and frame by frame.

Require the designated close-up to reach its requested guide set within
six ticks of each exchange, even under pressure. Verify both directions
by active IDs. Fail if a switch only changes the label, a threshold
oscillation inside the hysteresis band triggers repeated switches, or
deferred work persists 12 ticks after excess requests are withdrawn.

[Next · Check save and replay](replay.md) · [Measure performance](costs.md)
