# Evidence behind the checks

[Audit](audit.md) · [Controls](quality.md)

These sources explain failure modes. The numbers in the proposed
experiments are Ichor trial criteria. None is a measured Ichor result.

- **Shared memory.** Apple exposes [unified memory and allocation queries](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L346-L356)
  and [counter sampling support](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L549-L559).
  [Command buffer endpoints](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLCommandBuffer.hpp#L127-L133) cannot isolate
  overlapping passes. Check actual hardware and [adapter clocks](../character-shading/devices.md).
- **Particle capacity.** Quake III's [client pool](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/cgame/cg_localents.c#L80-L90)
  frees its oldest effect when full. Godot 4.5 documents that reducing
  an emission ratio can leave the full [2D](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/GPUParticles2D.xml#L63-L70)
  and [3D](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/GPUParticles3D.xml#L76-L83) allocation and processing cost.
  Exercise real capacity and check the [substitute](cues.md) independently.
- **Recognition.** Borrow a [second visual signal beyond colour](https://github.com/w3c/wcag/blob/1c963c2e30c429e04071ce0d4d564f2382642d29/understanding/20/use-of-color.html#L13-L17)
  and a [3:1 contrast starting point](https://github.com/w3c/wcag/blob/1c963c2e30c429e04071ce0d4d564f2382642d29/understanding/21/non-text-contrast.html#L12-L37)
  from W3C guidance for web content. A moving scene needs a separate
  [player trial](readability.md). These checks establish no WCAG claim.
- **Lighting.** Godot's [SDFGI documentation](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/Environment.xml#L215-L220)
  distinguishes moving lights from dynamic blockers and warns about thin
  walls. [Bias and occlusion](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/Environment.xml#L232-L243) can exchange
  leakage for dark patches. Measure lit and dark witnesses together.
- **Navigation.** Detour can [reject an obstacle request](https://github.com/recastnavigation/recastnavigation/blob/9f4ce64458dfae86e1239c525ddc219c4e9e06f1/DetourTileCache/Source/DetourTileCache.cpp#L358-L372)
  and [rebuild tiles incrementally](https://github.com/recastnavigation/recastnavigation/blob/9f4ce64458dfae86e1239c525ddc219c4e9e06f1/DetourTileCache/Source/DetourTileCache.cpp#L585-L604). A queued
  change alone cannot prove the [route](rubble.md) is current.

[Next · Review the evidence sequence](../../../PROGRESS/surfaces.md#checks-before-presets)
