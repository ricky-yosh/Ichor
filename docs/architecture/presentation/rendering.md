# Rendering

Ichor needs one 2D/3D presentation system for sprites, tilemaps, vector primitives, meshes, materials, cameras, lighting, shadows, text, UI compositing, render-to-texture, post-processing, multi-camera/layer ordering, DPI/color-space handling, streaming, and debug visualization.

The architectural direction is a render-world snapshot plus a render graph: gameplay state is extracted at defined synchronization points; graph passes declare resource reads/writes and dependencies; renderer-owned caches manage GPU resources. Projects need established pipeline choices and supported customization seams for shaders and passes. The editor and agents should inspect graph structure, renderer capabilities, shader diagnostics, captures, and timings through typed APIs, with GPU submission and resource lifetimes internal to the runtime. Headless execution must omit presentation cleanly.

Backend, graph library, shader toolchain, and pipeline defaults remain undecided until targets and Blood's native interop/toolchain capabilities are known. See [rendering research](../../research/subsystems/presentation/rendering.md) for options, prior art, dependencies, and open questions.
