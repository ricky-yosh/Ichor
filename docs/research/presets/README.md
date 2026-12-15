# Comparing three playable previews

[Design](../../architecture/presentation/presets/README.md) · [Surfaces handoff](../surfaces/quality.md) · [Progress](../../../PROGRESS/presets.md)

**Research only.** A preset describes an editing task. A target
describes what a particular build should ship. Combining those two
answers into one low-to-high scale would make Final misleading.

## What production systems demonstrate

| Primary evidence | Consequence for Ichor |
| --- | --- |
| Unity's [quality editor](https://github.com/Unity-Technologies/UnityCsReference/blob/a322ce5f78a82cf7ea211857a45338136ed7a22f/Editor/Mono/Inspector/QualitySettingsEditor.cs#L266-L281) tracks platform defaults and exclusions. Its [level API](https://github.com/Unity-Technologies/UnityCsReference/blob/a322ce5f78a82cf7ea211857a45338136ed7a22f/Runtime/Export/Graphics/GraphicsManagers.bindings.cs#L260-L264) distinguishes expensive changes. | Keep target-specific combinations. Tell the caller exactly which work a change needs before accepting it. A level number cannot explain a pending rebuild. |
| Godot distinguishes [stored values from feature overrides](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/ProjectSettings.xml#L95-L107). A [restart hint](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/ProjectSettings.xml#L234-L241) alone cannot defer activation. | Inspect the resolved plan and the view actually presented. Publish only after validating the replacement. |
| Godot separates [renderer features and driver availability](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/rendering/renderers.rst#L37-L47) and supports [3D scale independent of 2D](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/rendering/multiple_resolutions.rst#L572-L578). | Probe the specific path. Preserve UI readability and native pixel constraints when changing scene detail. |
| Filament exposes [typed options per view](https://github.com/google/filament/blob/003e5005713cba55cbd3f3a423c472000b96b868/filament/include/filament/View.h#L347-L365) and [bounded dynamic resolution](https://github.com/google/filament/blob/003e5005713cba55cbd3f3a423c472000b96b868/filament/include/filament/Options.h#L79-L90). | Send small records to consumers. A target can specify a range and policy. Record the choice each frame. |

These are documented mechanisms and source interfaces. They establish
neither Ichor compatibility nor a performance result. A single global
setting would also make two previews disagree about shared resources.

## Trial order

1. Bind [example targets](targets.md) and test [resolution and refusal](negotiation.md).
2. Compare [matched replays](replay.md), [warnings and concealment](warnings.md)
   and [mid-session changes](switches.md).
3. Measure [startup, frame tails and memory](measurement.md) on each
   target. Keep failed, incomplete and degraded trials visible.

[Next · Specify a shipping configuration](targets.md)
