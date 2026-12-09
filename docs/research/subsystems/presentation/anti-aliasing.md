# Anti-aliasing and reconstruction

**Recommendation for review.** Evaluate spatial AA, multisampling, and temporal reconstruction per rendering path. Compare moving edges, newly revealed surfaces, and pixel-art overlays on the same hardware.

> Capability map only. No default AA method, upscaler, or dependency is selected. AA belongs to the renderer pipeline and should be configurable per camera or viewport where technically supported.

## Techniques and tradeoffs

| Method | What it handles well | Costs and failure modes | Likely use |
| --- | --- | --- | --- |
| Spatial post-process (FXAA/SMAA) | Cheap edge cleanup on the current image; no history, motion vectors, or special scene geometry data | Can soften thin lines and text; cannot recover samples/details missing from the current image; edge detectors may misread high-frequency textures | Broad fallback, low-end profile, UI/composition edge cleanup when kept separate from crisp UI |
| MSAA | Geometric silhouette coverage; stable under motion and no temporal ghosting; supported as a fixed-function pipeline feature on major APIs | Extra multisample storage/bandwidth and resolve work; shading often still once per pixel, but per-sample shading costs more; less effective for shader/specular/transparent aliasing; complicates deferred paths and resource resolves | 3D forward renderers and vector/line primitives when target hardware permits |
| SSAA / supersampling | General image quality including shader and transparency detail, with a straightforward mental model | Cost grows with rendered pixel count; memory and bandwidth rise sharply; downfilter may soften pixel art and UI | High-quality/offline capture or user-selected quality mode |
| Temporal AA (TAA) | Combines subpixel samples across frames; improves geometry, shader and some transparency aliasing at modest per-frame sample counts | Needs history, jitter, motion vectors or reprojection; can blur, ghost, trail, or disocclude poorly; camera cuts/teleports/new objects require history rejection or reset | Optional 3D quality mode where temporal stability matters more than perfectly crisp motion |
| Temporal upscaling (e.g. FSR 2, TSR, DLSS, XeSS) | Reconstructs display-resolution output from a lower internal resolution using history plus motion/depth inputs; can trade GPU cost for output resolution | Integration needs correct motion vectors, depth convention, jitter, exposure and reactive/transparency masks as applicable; artifacts and platform/library constraints; temporal latency/ghosting and content sensitivity remain | Optional 3D performance mode after renderer supplies the required inputs and validation |

There is no single best method for the whole engine. Preserve independent render scales for 3D, pixel-art/2D, and UI composition: pixel art may require nearest-neighbor integer scaling and no temporal filtering, while smooth vector art can benefit from MSAA or analytic coverage. Keep UI/text composited at display resolution by default so 3D scaling does not blur legibility. Per-material alpha-to-coverage or alpha hashing can help foliage/cutout edges but must be explicit because it changes coverage/transparency behavior.

## Decision shape

**Recommend an AA capability interface, not an early algorithm choice.** Describe available methods and required inputs/costs as renderer capabilities; let projects choose an explicit quality/performance profile and allow per-camera overrides only when supported. At minimum, design for a cheap spatial fallback, MSAA where supported, configurable render scale, and a temporal-history interface. Do not promise an upscaler until its platform, licensing, shader and motion-data integration are validated.

The renderer contract should carry history invalidation reasons (camera cut, resize, scene load, object/material discontinuity), per-frame jitter, velocity convention, depth convention, and render/display dimensions. Capture metadata should record these values and the selected method. This keeps a future temporal method from forcing game code to own opaque per-frame state.

## Validation and agent access

- Build representative automated scenes: subpixel thin geometry, near/far motion and occlusion, foliage/cutouts, transparency, emissive/high-contrast detail, animated meshes, particle effects, text/UI, pixel art, and camera cuts.
- Render fixed camera/tick sequences at defined output sizes and compare captures with documented perceptual/image-difference thresholds. Include motion sequences: a single still cannot expose temporal ghosting, flicker, or history instability.
- Record frame time, GPU pass timing, internal/output resolution, memory use, and artifact screenshot/diff per method and device profile. Thresholds should be per supported device class, not a universal milliseconds promise before platform targets are selected.
- Expose method/capabilities, history reset count/reason, resolution scale, and capture/diff artifacts through discoverable typed APIs and the CLI. Agents should be able to set a test profile and capture a deterministic sequence without driving GUI controls.

## Reusable implementations and evidence

- [Godot's 3D AA comparison](https://docs.godotengine.org/en/latest/tutorials/3d/3d_antialiasing.html) documents practical differences across MSAA, TAA, FSR2, FXAA, SMAA, and SSAA, including transparency caveats, blur, ghosting and mobile support. It is useful comparative evidence, not a universal benchmark; its compatibility table is specific to Godot's renderer and version.
- [AMD FidelityFX Super Resolution 2 manual](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/super-resolution-temporal/) documents a reusable open temporal-upscaling implementation and its concrete requirements: depth, correctly scaled current-to-previous motion vectors, history, frame delta, and optional masks/configuration. Integration complexity is substantial, and performance/quality vary by hardware and scene.
- [Unreal TSR documentation](https://dev.epicgames.com/documentation/unreal-engine/temporal-super-resolution-in-unreal-engine) describes a platform-agnostic temporal upscaler, history rejection, spatial fallback, and content caveats. Its quality/performance examples are vendor-reported engine results, not portable guarantees.
- [Vulkan MSAA sample](https://docs.vulkan.org/samples/latest/samples/performance/msaa/README.html) explains multisampling and notes tile-based GPUs may keep samples in tile memory, resolving on writeback. This can reduce external-memory traffic on some architectures but is not a cross-device cost guarantee.
- [Apple's Metal MSAA sample](https://developer.apple.com/documentation/Metal/improving-edge-rendering-quality-with-multisample-antialiasing-msaa) demonstrates sample-count selection, resolve paths and HDR considerations; the optimized tile-based path is device-family specific.
- A spatial option can be implemented internally or reused where license/maintenance permits; FXAA is a simple post-process, while [SMAA's project](https://github.com/iryoku/smaa) provides reference shaders and papers. Check licensing, shader ports, and target support before adopting any code.

These sources establish techniques and their data/quality tradeoffs. They do not establish an Ichor default or a target-hardware performance ranking.

## Dependencies and Blood gates

Depends on the render graph, per-camera render settings, motion-vector/depth conventions, material transparency model, color management, frame timing, asset shaders, and capture tooling. Temporal techniques additionally depend on persistent GPU history resources, accurate transforms/deformation velocities, history invalidation, and stable GPU resource lifetimes.

Before choosing a concrete library or implementing a GPU path, determine whether Blood can build/link the selected native or shader toolchain, call its ABI safely, and ship required platform binaries. Required platforms and minimum GPU/API feature levels also determine which methods are contractual versus optional. Those facts are unavailable while Blood is unreleased; the capability contract and test cases can be established now.

## Open questions

- Which project-level rendering profiles and per-camera overrides should be part of the public game API?
- Is a crisp pixel-art path a required engine capability, and what guarantees are expected for integer scaling and UI composition?
- Which platform classes and minimum GPU features are contractual?
- Should temporal upscaling be a core optional integration seam or a plugin capability, once target, licensing and Blood ABI are known?
- What image-difference metric and device-specific performance budgets should release validation enforce?
