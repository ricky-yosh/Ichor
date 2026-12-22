# Local mist and shadowed shafts

[Composition](../../architecture/presentation/atmosphere/media.md) · [Doorway test](doorway.md)

## Compare three costs

| Candidate | What it buys | Visible failure |
| --- | --- | --- |
| Analytic height fog | Integrate density along a ray without history. Cheap ground mist and distant falloff. | Fills dry interiors and cannot resolve a moving light behind a column. |
| Local shapes | Intersect boxes or spheres, fade boundaries and integrate constant segments. Control a doorway without a full grid. | Overlap, textured edges and light variation increase work. One light value per shape loses the shaft. |
| Shadowed volume | Divide the view into tiles and depth slices. Inject density, evaluate lights with shadows, then accumulate toward each pixel depth. | Thin gaps disappear, slices band, light loops and history cost memory and time. |

## What engines demonstrate

Godot 4.5 exposes [height density](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/Environment.xml#L105-L110) and
[local FogVolumes](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/FogVolume.xml#L4-L10) inside its volumetric path.
Its manual restricts that path to [Forward+](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/volumetric_fog.rst#L5-L14) and describes
[moving-light trails](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/volumetric_fog.rst#L77-L89). The cheap local intersection path
above is an Ichor comparison idea.

Unity HDRP documents [masks, priorities and blend distance](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Documentation~/local-volumetric-fog-volume-reference.md#L13-L20).
Its source samples [punctual shadows](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/VolumetricLighting/VolumetricLighting.compute#L373-L393),
[reprojects volume history](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/VolumetricLighting/VolumetricLighting.compute#L690-L706)
and [continues analytically beyond the grid](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/AtmosphericScattering/AtmosphericScattering.hlsl#L299-L330).
That last path explicitly notes a brightness approximation. A
[transparent forward pass](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassForward.hlsl#L228-L240)
can evaluate atmosphere. This alone cannot guarantee correct refraction.

## Decision to test

Keep the first two paths for stable haze. Add a bounded grid where a
shaft must visibly follow a moving lamp and blocker. Compare a fresh
light term on top of stable history against rejecting changed cells
and against spatial filtering alone. Turn down history before losing
the light. Cap shadowed lights and local shapes by declared priority.
Report exclusions and test overflow. A glowing billboard cannot pass
the blocked-light comparison.

[Next · Trace the glass and the cut](doorway.md)
