# Presentation systems

Follow world data from simulation to a visible frame. The editor and the game can each consume a different view of the same world.

| Capability | Scope |
| --- | --- |
| [Rendering](rendering.md) | 2D and 3D passes, graphics backends, and frame capture |
| [Fast Preview, Balanced and Final](presets/README.md) | Platform settings, overrides, inspection and safe changes during play |
| [Visibility and geometry detail](geometry/README.md) | Per-view culling, conventional levels and optional virtualized geometry |
| [Atmosphere and weather](atmosphere/README.md) | Daylight, haze, local fog and cloud lighting from 2D layers to fly-through volumes |
| [Water and decals](surfaces/README.md) | Banks, oceans, underwater light and marks on streamed and moving surfaces |
| [Character shading](character-shading/README.md) | Hair and skin from dialogue close-ups to lower-end crowds |
| [Anti-aliasing and reconstruction](anti-aliasing.md) | Spatial, multisample, temporal AA, and temporal upscaling tradeoffs |
| [Particles and VFX candidate](../../research/rendering-simulation/particles.md) | Emitter authoring, CPU and GPU paths, contact, overdraw and protected cues |
| [Animation](animation.md) | Clip sampling, blending, procedural tracks, and pose ownership |
| [Player UI](ui.md) | HUDs, menus, world controls, gameplay input, focus and accessibility |
| [Editor workspace](../tooling/reactive-canvas.md) | Authoring tools, personal panels and session feedback |

[Rendering, shader portability and reconstruction deep dive](rendering-design.md)

The editor stays responsive during [live pause](../../decisions-made/engine-control.md#pausing-a-live-world).
Check the [door at the unchanged tick](../tooling/canvas-events.md#accepted-cli-edit-observed-by-gui).
Clock choices for game menus and other presentation layers remain open.
