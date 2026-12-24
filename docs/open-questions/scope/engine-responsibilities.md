# What should developers be able to rely on Ichor to do?

Compare the [beta workflows](../../../PROGRESS/implementation.md#beta-workflows)
with the [architecture proposals](../../architecture/README.md). Which
parts of each boundary should games be able to rely on across profiles?

| Area | Question to settle |
| --- | --- |
| Runtime and world state | How do developers represent a world and control when its systems update? |
| 2D and 3D presentation | Which rendering services can sprites, meshes, cameras, and UI share? |
| Input, audio, and physics | How can games use these capabilities independently and supply custom behavior? |
| Content and tools | How does an asset move from authoring through import, preview, and packaging? |
| Platforms | Which device and operating-system details should game code need to know? |
| Extensibility | How can a developer add a new system, such as dialogue or terrain streaming? |

**Start with one boundary.** Pick an area and describe what the engine provides, what the game controls, and what happens if a game never uses it. Try the proposed boundary against the [reference games](../../decisions-made/game-targets.md) and a different genre that could expose a hidden assumption.
