# Sky light and distant terrain

[Architecture](../../architecture/presentation/atmosphere/README.md) · [Valley test](valley.md)

## Evidence

**Released engine.** Godot 4.5 offers a [gradient and sun controls](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/ProceduralSkyMaterial.xml#L6-L10)
and a [Preetham daylight model](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/PhysicalSkyMaterial.xml#L6-L9).
A sky material alone establishes neither ground irradiance nor haze
at the mountain's distance.

**Production method.** Sébastien Hillaire's [EGSR 2020 paper](https://github.com/sebh/sebh.github.io/blob/5ff2f5d48b498a83a92b07c9bab3e7e92066e886/publications/egsr2020.pdf),
§§5.2–5.5, separates solar transmittance and approximate multiple
scattering from the view-dependent sky and aerial perspective. The
sky lookup concentrates samples near the horizon. The sun disk is
composited separately. The camera volume stores added light and mean
transmittance along the path to a surface. The paper cites *Fortnite*
in §5.4. Its Table 2 measures individual stages on an NVIDIA 1080 and
iPhone 6s. Those timings cannot price an Ichor frame.

**Research code.** Hillaire [confirms Unreal Engine use](https://github.com/sebh/UnrealEngineSkyAtmosphere/blob/183ead5bdacc701b3b626347a680a2f3cd3d4fbd/README.md#L3-L6).
His [Windows comparison demo](https://github.com/sebh/UnrealEngineSkyAtmosphere/blob/183ead5bdacc701b3b626347a680a2f3cd3d4fbd/README.md#L8-L20) has a [fast camera
volume path](https://github.com/sebh/UnrealEngineSkyAtmosphere/blob/183ead5bdacc701b3b626347a680a2f3cd3d4fbd/Resources/RenderSkyRayMarching.hlsl#L345-L370) incompatible
with colored transmittance in that variant. Test sunset reds explicitly.
Bruneton's [precomputed model](https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/34f14e745cff948f4ca3157d1b62a445ffa7286f/atmosphere/model.h#L33-L69) exposes sky radiance, radiance
to a point and sun plus sky irradiance. Use it as a second calculation
for a fixed atmosphere. Changing the medium requires fresh precomputation.

## Decision to test

Start with matched sky, direct sun and ambient curves plus analytic haze.
This gives artists control at low cost but can miss the bright region
around the sun and leave ridges too blue or too sharp. For dynamic
daylight try Hillaire-style tables. Rebuild medium-dependent data on
profile edits and update view-dependent data with the camera and sun.

Compare colored transmission and higher-sample ray integration where
the fast path loses long-path color, fine shadow detail or dense aerosol
behavior. Varying the art curves per shot would hide those failures.
Keep high-sample controls outside the gameplay budget.

[Next · Test noon and sunset](valley.md)
