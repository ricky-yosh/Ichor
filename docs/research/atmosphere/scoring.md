# Score a whole sequence

[Three scenes](fixtures.md) · [Capture rules](../../architecture/tooling/verification-design.md) · [Device costs](costs.md)

**Illustrative tolerances.** Register thresholds and reference identities
before comparing. No target has passed them.

## Freeze independent controls

Use known geometry and analytic absorption for the simple cases. For
scattering, commission a separate offline integration of the frozen
lights, densities, phase functions and geometry. Disable its history.
Double samples or halve step lengths until changes stay below a quarter
of each tolerance twice. Keep sample counts, seeds and calibration
residuals. A second run of the candidate cannot validate its own bias.

Record per-frame masks from reference geometry and tracks. Include
horizon edges, newly uncovered surfaces, the lit and blocked shaft,
the departed lamp footprint, the cloud boundary and each receiver.
Missing controls, empty required regions, zero denominators or unresolved
reference noise make a case incomplete. Score all 600 frames per view.
Save the first failure, worst frame, duration and full-frame and masked
diffs with pass names, revisions, history age and reset reason.

## Proposed rejection rules

- **Color.** Use scene-linear Rec.709 D65 luminance for energy and
  contrast. For color compare matched pixels after the same fixed SDR
  display transform and conversion to Lab under D65. Fail a patch with
  median CIEDE2000 over 3 or 95th percentile over 6. Report clipping.
- **Light trails.** Subtract the lamp-off reference. Define vacated
  pixels as lit above 20% of peak lamp response in the last six frames
  and now below 1% in the reference. Fail p95 residual above 5% of
  that peak for two consecutive frames. Require the live and blocked
  region means within 10% of peak of their respective references.
- **Transitions.** Track the signed candidate-minus-reference error
  at corresponding visible samples. Fail p95 absolute change above
  5% of a fixed lit-white reference between consecutive frames. Compare
  cut and newly visible pixels directly to the destination reference.
  Review transitions at playback speed for pumping or sliding shadows.

Fork at tick 300 to resize to 75% of the viewport, halve render scale,
disable history or switch quality. Restore at 420. Test discontinuous
sun and profile edits and a seek to tick 60 with the camera fixed.
Compare each first incompatible frame to a fresh render of that same
state, jitter and view. Require zero invalid history reads, identical
visibility and HUD, and p95 luminance difference below 1% of lit white.
Log the first contributing tick after every reset. Never compare pixels
across unrelated viewpoints.

[Next · Trace worst frames](costs.md)
