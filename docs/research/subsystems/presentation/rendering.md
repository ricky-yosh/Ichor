# Rendering

**Recommendation for review.** Compare a portable GPU layer, a higher-level renderer, and native backends at the same feature tier. Trace one sprite and one skinned mesh from assets to an inspectable frame.

> This is a capability and boundary map. No graphics backend or pipeline is selected.

Next, compare [native 2D lighting, optional 3D passes and progressive preview](lighting.md).
For close-ups and crowds, see [hair and skin comparisons](../../character-shading/README.md).
For culling, mesh levels and virtualized detail, see [geometry comparisons](../../geometry/README.md).
For skies, fog and weather fronts, see [atmosphere comparisons](../../atmosphere/README.md).
For shores, oceans and moving marks, see [water and decal comparisons](../../surfaces/README.md).

## Capability map

The renderer should support 2D sprites/tilemaps and vector primitives; 3D meshes, materials, cameras, lighting, shadows, and environment; text and UI compositing; render-to-texture and post-processing; multi-camera/layer ordering; resize, DPI and color-space handling; resource streaming; and debug visualization. A renderer should expose a coherent view of both 2D and 3D rather than treating one as a separate product.

Represent a frame as a render graph: named passes declare resource reads/writes and ordering constraints. The graph can validate hazards, manage transient targets, expose pass timings, and produce useful captures for both people and agents. Render graphs are an architectural direction, not a commitment to a particular graph library or to make every pass user-authored. Provide established pipelines (for example forward, clustered forward, and deferred) as engine choices, while allowing custom passes/material shaders for specialized games. Deferred rendering can simplify many-light shading but consumes bandwidth/storage for G-buffers and complicates transparency and some MSAA paths; forward/clustered-forward better fit transparency and multisampling, but have different lighting costs. Keep these as selectable pipeline families rather than forcing one model across all devices.

## Architecture options

| Option | Strengths | Costs / fit |
| --- | --- | --- |
| Own a thin backend abstraction over native APIs | Maximum control over resource model and scheduling; keeps game API stable | Highest platform, driver, shader compiler, and debugging burden; Blood FFI may be a blocker |
| Adopt bgfx | Mature C API and broad backend list including Direct3D, Metal, Vulkan, OpenGL, WebGL; deliberately designed as a bring-your-own-engine layer ([overview](https://github.com/bkaradzic/bgfx/blob/master/docs/overview.rst)) | Must validate exact target/version support, threading rules, shader workflow, bindings and license/dependency policy; graph and material abstractions remain Ichor's responsibility |
| Adopt wgpu | Safe Rust API and cross-platform graphics abstraction over modern APIs ([project docs](https://wgpu.rs/doc/wgpu/index.html)) | Rust runtime/FFI interop and supported target matrix must match Blood; may be an architectural mismatch if Blood expects a C ABI or different runtime |
| Adopt a higher-level render-graph library | Can provide lifetime-aware resource scheduling, transient allocation, and pass ordering; examples include [Filament's FrameGraph](https://github.com/google/filament/tree/main/filament/src/fg) and [The Forge](https://github.com/ConfettiFX/The-Forge) | Graphs are not full renderers; portability, maintenance, binding costs, extension seams, and integration with chosen backend must be evaluated |
| Integrate a complete engine renderer | Fastest path to a feature-rich, proven pipeline; Godot documents multiple renderer tiers for device/feature tradeoffs ([renderer overview](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html)) | Strong coupling to another engine's object model, tooling, asset pipeline and lifecycle; difficult to make Ichor's shared world state authoritative |

Do not choose by API fashion alone. Evaluate target coverage, shader language and cross-compilation, device loss/recovery, headless mode, capture tooling, license, native ABI, and maintenance activity when Blood and target platforms are known.

**Proven prior art, not endorsement.** [bgfx](https://github.com/bkaradzic/bgfx) is a BYO-engine graphics layer with multiple desktop, mobile, and web backends and explicit API/render-thread rules. [wgpu](https://wgpu.rs/) is a safe Rust graphics API with a WebGPU-oriented portability model. Both demonstrate viable abstraction strategies; neither settles Ichor's shader model, render graph, platform promises, or Blood integration. Exact target support changes by release and must be rechecked against Ichor's distribution matrix.

## Proposed boundaries

- Blood game code creates/updates engine-level render components and materials. It does not own GPU command submission.
- Extract a render-world snapshot from gameplay ECS state. Renderer-owned caches map stable asset/component IDs to backend resources; uploads and destruction happen at defined synchronization points.
- Separate logical camera/world coordinates from platform pixel coordinates; define a documented 2D coordinate convention, depth convention, color space and unit scale.
- Use the render graph to compose opaque, transparent, 2D, UI, and post-process passes. Preserve explicit ordering for transparency and layered 2D scenes.
- Keep shader/material customization possible without exposing backend handles as the default user API. Backend escape hatches remain advanced extensions.
- Allow headless/server runs to omit presentation entirely. Tests and agents can inspect render graph structure, assets, camera state, and frame diagnostics without a visible window.
- Define deterministic scene fixtures and image-capture tests with pinned resolution, color space, assets, frame/tick, and backend metadata. Compare images with tolerances and report changed regions plus graph/GPU timings; pixel equality across GPUs is not a safe default contract.
- Make renderer capabilities, active pipeline, pass graph, resource residency, shader diagnostics, and capture results discoverable through typed tool operations. Agent workflows should be able to request a frame/capture and inspect structured results without GUI use; native command submission and resource lifetime management remain runtime-owned.

## Dependencies

World snapshots and change tracking; schedule/frame clocks; asset import, GPU upload and hot reload; platform window/surface/input; animation pose outputs; UI draw data; serialization for materials/scenes; frame capture, GPU labels and profiling. Agent tooling should inspect renderer state through typed snapshot/query APIs and invoke edits or captures through JSON-RPC; high-frequency GPU operations remain inside the runtime.

## Open questions

- Which platforms and minimum GPU feature levels are contractual?
- Which backend/library best fits Blood ABI, licensing and deployment constraints?
- How are shader source, variants, compilation errors, reflection and hot reload surfaced to game code and tools?
- Which default pipelines and lighting/shadow capabilities should the engine promise?
- Are render passes user-extensible in Blood, via plugins, or both?
- How do deterministic captures/replays pin frame timing and asset versions?

## Blood gates

Before selecting a native backend, establish whether Blood can call C ABI libraries, manage callback/resource lifetimes, load dynamic libraries, build native dependencies, and target required window/surface APIs. If not, isolate rendering behind an out-of-process or host runtime boundary only if latency and deployment permit. The engine capability contract can be designed now; concrete backend selection cannot.

## Evidence and references

- [bgfx repository and supported backends/platforms](https://github.com/bkaradzic/bgfx) and [threading internals](https://github.com/bkaradzic/bgfx/blob/master/docs/internals.rst) document a concrete cross-platform BYO-engine approach and its thread-affinity constraints.
- [wgpu documentation](https://wgpu.rs/) describes a Rust API organized around WebGPU concepts; target and feature availability must be checked per release.
- [Godot renderer overview](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) demonstrates shipping multiple renderer tiers for device and feature tradeoffs.
- [The Forge](https://github.com/ConfettiFX/The-Forge) and [Filament](https://github.com/google/filament) are inspectable open-source implementations for render graph and renderer design. Their existence is evidence of reusable work, not proof they fit Blood's ABI or Ichor's ownership model.


Check each proposed backend against the windowing, compute, and texture-format requirements of the target. [wgpu target and backend matrix](https://github.com/gfx-rs/wgpu) · [AA and reconstruction](anti-aliasing.md)
