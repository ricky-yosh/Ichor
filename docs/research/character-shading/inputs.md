# Freeze the inputs before comparing images

[Four shots](fixtures.md) · [Scoring rules](checks.md) · [Asset handling](../../architecture/delivery/asset-workflow.md)

**Proposed lab setup.** No licensed comparison kit, fitted profiles,
reference frames or captured poses are registered in Ichor.

## Source controls

- For static geometry, try Lee Perry-Smith's [Infinite head scan](https://github.com/NVIDIAGameWorks/FaceWorks/blob/1624b67e26b984d393f053fbf2761e5c6207b44e/samples/media/LPSHead/Infinite-Scan_License.txt#L1-L17)
  with the [FaceWorks sample inputs](https://github.com/NVIDIAGameWorks/FaceWorks/blob/1624b67e26b984d393f053fbf2761e5c6207b44e/samples/d3d11/scenes.cpp#L675-L687).
  Retain attribution. Verify scale, mesh closure and map encoding.
  The sample's deep-scatter map alone cannot establish physical thickness.
- For isolated strand coverage, try AMD's [Ratboy mohawk and short
  hair pairs](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdfb964e38522fda812bf23169bc5fa603/src/TressFXSample.cpp#L470-L492)
  with their own bindings. Check rights before use. These separate SDK
  controls cannot qualify a moving human portrait.
- Require one cleared, rigged human head with ears, neck, eyes, teeth,
  hand occluder, measured scale, de-lit textures and paired card and
  curve products per style for the **same** rig. Register six or more
  calibrated reflectance sets, profile fits, origin, license and permitted
  uses. Include artist-approved references for each look.
- Fit a curved reflective metal armor plate beside the jaw on the same
  rig. Keep part of the plate visible below a moving lock. Register its
  rights, mesh, binding, normal map, conductor reflectance and roughness
  map with polished and brushed patches. Use the [portrait rig](#portrait-rig)
  and [reference pair](scoring.md#reference-pair) for the dialogue sweep.
  Archive the key and environment tracks, neutral-patch exposure, white
  balance, tone curve, lock trace and plate masks with the metal inputs.

## Portrait rig

Use metres, Y up, face toward +Z, origin at head center. Place the
camera at (0, 0, 1) looking at the origin. Set vertical field of view
so head height at the origin spans 70% of the frame. Orbit a D65 square
key facing the origin at 2 m radius, 15° elevation, azimuth from +Z
toward +X. Use 40 cm and 5 cm widths, both calibrated to 1,000 lux
at the origin on a plane facing the light. Start with a black environment.
Fix the warm repeat's environment map, orientation and intensity by hash.

Archive SHA-256 digests of all sources, products, conversions, masks,
camera matrices, lights, 60 Hz pose buffers and reset flags with the
[fixture manifest](../../../PROGRESS/evidence.md). Include warm state,
branch points, render settings and sample times. Missing bytes or a
changed digest block direct comparison. Never fit per candidate.

[Next · Replay the four shots](fixtures.md)
