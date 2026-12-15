# Character shading evidence

[Architecture and production target](../../architecture/presentation/character-shading/README.md) · [Milestones](../../../PROGRESS/character-shading.md)

**Research only.** Compare the same authoring data and recorded poses.
A detailed groom can use a cheap light model. A card can use several
fiber lobes. Changing both at once hides the cause of an improvement.

| Question | First comparison | Reason to spend more |
| --- | --- | --- |
| [Hair shape and shadows](hair.md) | Filtered cards vs strands with bounded layers | Close views expose flat planes, missing wisps or solid clumps of shadow |
| [Hair lighting](hair.md) | Shifted highlights vs separate fiber paths, then inter-fiber scatter | Highlight tracks, backlight or pale interiors disagree with reference |
| [Skin](skin.md) | Local lookup vs gated screen diffusion with the same thin-area lighting | Moving shadow softness or complexion fails |
| [Hidden skin](skin.md) | Edge fallback vs a surface atlas or traced transmission | Crop, occlusion or ear tests still fail at acceptable cost |

## What has actually been shown?

- **Game lineage.** [The Forge contributors](https://github.com/ConfettiFX/The-Forge/blob/cd5046893faba2dc7869243873bf01f02a6f0df9/README.md#L931-L934)
  report developing TressFX with AMD and Crystal Dynamics for *Tomb Raider*.
  Their later Metal 2 port used modified code and different assets. Neither
  the exact game shader nor current Apple Silicon performance follows.
- **Engine evidence.** [O3DE](https://github.com/o3de/o3de/releases/tag/2610.0)
  and [Filament](https://github.com/google/filament/releases/tag/v1.82.0)
  release sources, HDRP code and Blender implementations show mechanisms.
  No particular shipped game's skin settings or frame budget were verified.
- **Papers and samples.** Marschner's fiber paths and the separable
  diffusion method motivate comparisons. The evidence here comes from
  implementations and authors' examples. No paper benchmark or SDK
  timing has been reproduced in Ichor. No dependency or preset is selected.

[Next · Pin inputs](inputs.md) · [Four shots](fixtures.md) · [Score failures](checks.md) · [Measure on devices](costs.md)
