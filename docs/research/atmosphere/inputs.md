# Freeze the comparison inputs

[Scenes](fixtures.md) · [Image controls](scoring.md) · [Evidence workflow](../../../PROGRESS/evidence.md)

**Proposed recipe.** Build the diagnostic shots from primitives. No
licensed terrain, weather service or particular renderer is required.

## Valley shared by A and C

- Sample x from −4,000 to 4,000 and z from −504 to 7,496 m on an 8 m
  grid. Split each quad along the diagonal from minimum to maximum x
  and z. Use face normals and neutral Lambertian reflectance 0.18.
- Let `b(u) = max(0, 1 − |u|)`. Elevation in metres is the sum of
  `600 b((|x| − 2300)/1500)` for the flanks and
  `60 b((x − 150)/240) b((z − 2100)/360)` for a ridge crossing the
  moving shadow. Use a local tangent plane at sea level.
- For A's haze control, face pairs of squares toward the camera plane.
  At z = 125, 1,500 and 6,000 m use y = 100 m and pair-center x/z of
  −0.10, 0 and 0.10 respectively. Offset centers along x by ±0.02z.
  Full width and height are 0.032z. Emit 0.18 on the left and 0.72
  on the right as neutral linear radiance independently
  of lighting. Remove panels for the terrain and shadow runs.
- Use [Hillaire's Earth coefficients](https://github.com/sebh/UnrealEngineSkyAtmosphere/blob/183ead5bdacc701b3b626347a680a2f3cd3d4fbd/Application/SkyAtmosphereCommon.cpp#L11-L50)
  with lengths converted from km to m and inverse lengths divided by
  1,000. Keep the unit RGB source, angular radius and atmosphere ground
  parameter fixed. Double both aerosol scattering and extinction for
  the dense variant.

## What to archive

Bind each shot to a versioned manifest. Include SHA-256 digests for
mesh and product bytes, materials, light and camera tracks, masks,
sample times, color transform, weather inputs, expected events, reference
images and approved tolerances. Store the actual tracks and assets,
including any artist-authored variant. Pin the generator version and
random sequence. A seed alone cannot reproduce a noise field. Missing
inputs block qualification. Never silently replace the reference.

[Next · Light the valley](valley.md)
