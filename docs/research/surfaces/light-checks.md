# Score every light change

[Room and timeline](light-room.md) · [Reference checks](../atmosphere/scoring.md) · [Known limitations](evidence.md)

**Proposed limits at 1080p.** Subtract a matched, never-lit control
from the scripted sequence at fixed exposure. Use scene-linear
Rec.709 luminance. Reference direct visibility by independent segment tests.
For indirect light use a converged offline reference. Score the signed
difference from the expected lamp contribution in units of the local
unobstructed reference response. For each tracked point measure that
denominator with the wall removed and lamp on at the specified position,
even for the lamp-off step. Require a signal ≥10% of fixed lit white
and reference uncertainty ≤0.25% of that signal at every test sample.
Never drop low-signal samples to obtain a pass.

## Reject any of these

- **Leak or lost light.** Per patch per frame, fail p95 absolute
  direct error over 1% in shadow or over 5% in light. In shadow also
  reject a connected group of four or more edge-adjacent pixels above
  2% error. Require the correct lit side. Erode interiors by two output
  pixels and score the edge separately. Check legitimate bounce against
  its own reference.
- **Flicker.** During the pan track the same world points on the floor.
  Fail p95 absolute change in signed error over 5 percentage points
  between frames per patch or a shadow edge drifting over one pixel
  from its reference at half coverage. In 2D use the snapped camera.
  Compare newly visible points to the destination directly.
- **Stale update.** Direct light and the shadow must match on the first
  frame carrying the changed tick. Keep the seal throughout. For allowed
  indirect changes require p95 absolute error ≤5% in both vacated and newly lit
  masks by the second displayed frame and thereafter. Compare reflection
  misses to a current probe. Reject a retained silhouette, forbidden
  contribution or stale sample after a reset. At the cut on closure,
  check [RENDER-AA-001](../../architecture/presentation/rendering-design.md#testable-contracts).
  Record the reason and first new history sample. Fail if the cut view
  reuses prior history or the uncut control loses its valid history.

A moving lamp result cannot qualify an unsupported moving blocker.
Require at least 64 interior samples per patch and a reference response
above noise. Missing witnesses, calibration or reference convergence
mean incomplete. Inject a bright strip, alternate a two-pixel edge offset,
black out the lit side and replay a stale frame. Each must fail.

[Next · Check visible routes](rubble.md)
