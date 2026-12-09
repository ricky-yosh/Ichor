# Presentation systems

Follow world data from simulation to a visible frame. The editor and the game can each consume a different view of the same world.

| Capability | Scope |
| --- | --- |
| [Rendering](rendering.md) | 2D and 3D passes, graphics backends, and frame capture |
| [Anti-aliasing and reconstruction](anti-aliasing.md) | Spatial, multisample, temporal AA, and temporal upscaling tradeoffs |
| [Animation](animation.md) | Clip sampling, blending, procedural tracks, and pose ownership |
| [UI](ui.md) | Game screens, editor panels, input focus, accessibility, and layout |

[Rendering, shader portability and reconstruction deep dive](rendering-design.md)

**Integration question.** A paused world may still need an animated editor and a responsive game menu. Decide which clock advances each presentation layer.
