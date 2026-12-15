# How to score a frame

[Failure limits](checks.md) · [Inputs](inputs.md)

**Proposed protocol.** Freeze metric implementations, masks, tolerances
and variant requirements before evaluating a candidate.

## Reference pair

1. Isolate rasterization with a history-free reference at 8× each output
   dimension. Box-average linear samples and geometric coverage to native
   pixels. Use the candidate's geometry at the same instant.
2. Judge the intended look against the original groom and closed skin
   mesh with fitted multi-bounce [fiber](hair.md) and [skin](skin.md)
   transport. Include the [armor](inputs.md#source-controls) and its
   calibrated metal response in the dialogue reference. Match angle
   and color patches independently of the test views. Record fit residuals
   per material, including each metal finish. Start at 256 samples per
   pixel. Double samples for each reference, including the key-off metal
   control, with independent phases or seeds until each
   metric changes by less than a quarter of its tolerance twice running.
   Confirm categorical decisions in both repeats.

## Samples and arithmetic

- Score every output frame from ticks 0–599, giving 600 frames at 60 Hz
  or 300 even ticks at 30 Hz. Include all jitter phases. Report each view,
  tone, shot, region and frame separately. Never pool a tiny failing
  region into the rest of a face.
- Use independently rendered reference IDs and UV patches. For edges,
  take the union of fractional-coverage pixels and the two-output-pixel
  band on either side of the reference 50% coverage contour. Include
  each marked wisp even if it never reaches 50%. Divide sums by the
  number of selected pixels. Use nearest-rank percentiles.
- Compare scene-linear Rec.709 D65 luminance before grading. For a
  positive reference value `r`, relative error is `abs(test − r) / r`.
  Use the same metric on both renders. For skin color, fix exposure
  with an 18% neutral patch under the front key. Apply one registered
  SDR tone curve and sRGB encoding. Decode to linear sRGB, then convert
  to XYZ and Lab under D65 with unit reference white. Compute CIEDE2000
  per corresponding pixel with unit weights. Report clipping separately.
- Track moving samples by reference surface identity and barycentrics
  or curve ID and arc length. Use bilinear reconstruction in the prior
  frame, excluding visibility changes from that paired statistic only.
  Score newly visible samples immediately against the current reference.

An empty required mask, missing control, zero denominator or unconverged
reference makes that case incomplete. Register visible windows separately
for passages behind a blocker or out of frame.

[Next · Apply the visual checks](checks.md)
