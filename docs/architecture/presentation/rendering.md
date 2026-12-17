# Rendering

Ichor needs one 2D/3D presentation system for sprites, tilemaps, vector primitives, meshes, materials, cameras, lighting, shadows, text, UI compositing, render-to-texture, post-processing, multi-camera/layer ordering, DPI/color-space handling, streaming, and debug visualization.

The proposed implementation uses a render-world snapshot and render graph. Gameplay state is extracted at defined synchronization points; graph passes declare resource reads/writes and dependencies; renderer-owned caches manage GPU resources. Projects need established pipeline choices and supported customization seams for shaders and passes. The editor and agents should inspect graph structure, renderer capabilities, shader diagnostics, captures, and timings through typed APIs, with GPU submission and resource lifetimes internal to the runtime.

## Presentation modes

Use `none` for no graph compilation or GPU/window requirement, `null` for
graph and capability validation without GPU execution, `offscreen` for
rendering and capture without a visible window, and `windowed` for a
platform surface. An offscreen profile needs a working GPU or an explicitly
qualified software renderer. Record the actual adapter for the capture.
A mode declares which diagnostics remain
available; in particular, `none` still exposes configuration and capability
status, while `null` also exposes graph and shader-variant diagnostics. A
simulation-only run must select `none` or `null` rather than relying on an
ambiguous meaning of “headless.”

[Preview presets](presets/README.md) resolve the target and overrides
before extraction. The graph receives typed settings for each view.
The presentation mode determines which results can be observed.

Compare [lighting experiments](../../research/subsystems/presentation/lighting.md)
against a pinned capture profile. A progressive preview, a gameplay frame
and an offline reference have different cost and quality goals.

The [visibility and geometry proposal](geometry/README.md) derives
per-view draws from the snapshot and separates detail residency from
gameplay activation.

The [atmosphere proposal](atmosphere/README.md) connects weather, sun and
sky lighting, distance haze and shadowed volumes to the same graph.

The [water and decals proposal](surfaces/README.md) uses those views
for light across a waterline and material changes on streamed receivers.

The [character shading proposal](character-shading/README.md) applies the
snapshot and graph boundaries to hair visibility and skin diffusion.

The [particle proposal](../../research/rendering-simulation/particles.md)
compares CPU and GPU presentation. Simulation retains authoritative hits
and visibility permissions. Apply [cue checks](../../research/presets/warnings.md)
even when cosmetic work is exhausted.

Backend, graph library, shader toolchain, and pipeline defaults remain undecided until targets and Blood's native interop/toolchain capabilities are known. See [rendering research](../../research/subsystems/presentation/rendering.md) for options, prior art, dependencies, and open questions.
