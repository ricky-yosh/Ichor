# Find the first wrong frame

[Shots](fixtures.md) · [Capture contract](../../architecture/presentation/rendering-design.md#testable-contracts) · [Timing](costs.md)

**Illustrative limits only.** Register per-device tolerances and mandatory
regions before running. Start with these screens. No measurements exist.

Use the [reference pair, masks and scoring rules](scoring.md). Capture
linear HDR components, coverage, transmittance, IDs, depths, motion,
history validity and display output. Require separate close-up and
reduced-cost results. Keep protected locks, hairline, skin tone, blockers,
depth order and continuity on both. Only the close-up requires individual
marked wisps and resolved secondary highlights.

## Hair

Fail mean absolute coverage error above 0.05 in the silhouette band,
a lost required lock or wisp, inverted overlap order or silent overflow.
With the lock fixed, sweep the key in 1° steps. Compare the peak angle
in each registered reflection lobe window. Fail shifts over 5°.
For the transmitted rim, pale interior and fringe shadow require mean
linear luminance within 10% of reference. Repeat without hair to
isolate the shadow and compare per-lock light transmittance.

## Skin

- Per tone and patch fail median CIEDE2000 above 3. On fixed cheek
  transects compare the 10–90% diffuse shadow width and pore-region
  specular contrast (p95 minus p5). Fail relative error above 10%.
- Subtract the backlight-off control from mean linear luminance on
  each patch. Require lit ear response within 15% of reference. The
  blocked ear and thick neck must each stay below 5% of the **reference
  lit ear** response. Fix those masks before introducing the flag.
- Compare the common visible cheek against overscan and against a
  differently colored foreground occluder with identical shadowing and
  indirect light. Reject foreign diffuse samples, crop halos and leaks.

## Dialogue under one light

Apply the skin and hair limits above to the **same frames** as the
armor check on both paths. Register visible cheek, lock and plate masks
and highlight windows per finish during ticks 30–180. On each scored
frame use the same reference-visible interior pixels for both images.
For each pixel take `max(0, Y_key_on − Y_key_off)` in linear luminance
with only the key toggled. For each finish use its reference mean
response as `r` in the [relative error](scoring.md#samples-and-arithmetic)
of the two means. Zero reference response makes that window incomplete.
Fail on error above 10%, a missing required highlight or a response-weighted
centroid more than two output pixels from the reference (Euclidean distance).

Compare reference IDs, depths and skin diffusion masks at the crossing
over ticks 60–120, including each pixel's first reveal. Fail on diffusion
into metal, reversed lock order or a stale reflection. As a control, hold
the reference reflection fixed while its unoccluded centroid moves over
two pixels and require the comparison to flag that frame. Missing
reference coverage or separate exposures make the comparison incomplete.

## Motion

At each matched pixel compute signed coverage error against that frame's
reference. Fail p95 absolute change from the preceding error above 0.10.
Repeat on cheek and ear luminance normalized by the front-lit white
patch to catch pulsing. Fail any reuse of invalid history on reset, stale
trails or changes to the unaffected view. Apply [same-pose switch checks](../physics/hair/checks.md)
throughout each blend. Review at speed and frame by frame.

Save the first failure, worst frame, duration, per-region and full-frame
diffs. A pinned [FLIP](https://github.com/NVlabs/flip/blob/6540b718977062a930874cd054e82b866a2e8a70/README.md#L17-L30)
heatmap can aid review. Keep its [implementation](https://github.com/NVlabs/flip/blob/6540b718977062a930874cd054e82b866a2e8a70/misc/precision.md#L1-L14)
fixed. An image average cannot clear a failing lock, tone or transition.

[Next · Price passing candidates](costs.md)
