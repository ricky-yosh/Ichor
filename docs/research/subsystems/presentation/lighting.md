# Lighting experiments

**Open the door.** Put a glowing red object behind a door in a native 2D
tile room. Move a sprite past a one-tile wall as the door opens and closes.
Can we see the spill through the opening without light leaking through the wall?

These are proposed comparisons. Upstream examples show techniques we can
inspect. Ichor has no measurements or selected lighting stack.
The [two-room trace](../../surfaces/light-room.md) and [rejection rules](../../surfaces/light-checks.md)
define proposed controls for leakage, flicker and stale lighting.

## Native 2D first

Keep the camera path, light range, sprite order, pixel grid and output size
fixed. Capture closed, opening and open states, including a camera pan.

| Variant | What to change | What could go wrong |
| --- | --- | --- |
| [Masks and polygon occluders](https://github.com/godotengine/godot-demo-projects/tree/master/2d/lights_and_shadows) | Start with direct light and explicit shadow layers. Measure this as the fallback. | Hard edges and missing indirect color. |
| Distance field | Build a 2D distance texture from the same blockers and march toward the light for soft visibility. | Rebuilding after edits costs time. Thin walls can disappear at low resolution. This alone adds no bounce. |
| [Radiance cascades](https://github.com/Youssef-Afella/UnityURP-RadianceCascades2DGI) | Combine light sampled over successive distance ranges. Include field preparation and cascade merging. | Look for seams, flicker and excess texture memory. Distinguish direct emissive spill from actual reflected light with an occluded receiver. |

First fix acceptable leak, edge and stability limits against authored reference
frames and compare whole-frame cost including field rebuilds. Record any unmet quality target. Then
hold the frame budget fixed and compare visible spill, reflection and motion
quality. Sweep internal resolution separately. The cascade demo reports RTX
3060 testing. Apple GPU cost and shader portability remain open.

For 2.5D sprites, reuse the 3D normal–light dot product with a virtual light
height. [Height affects shading](https://github.com/godotengine/godot-docs/blob/master/tutorials/2d/2d_lights_and_shadows.rst)
without defining a shadow volume. A depth test cannot infer authored sprite
order. Use orthographic 3D when actual geometry should govern visibility.

## Optional 3D gameplay paths

| Small comparison | Integration and fallback | Evidence to collect |
| --- | --- | --- |
| Character under a tree | Compare [PCF and PCSS on identical cascaded shadow maps](https://github.com/bkaradzic/bgfx/tree/master/examples/16-shadowmaps). Keep PCF as fallback. | Contact softness, shimmer, thin branches and sampling cost. |
| Reflective floor and moving actor | Add [screen-space reflections](https://github.com/google/filament/blob/main/filament/include/filament/Options.h) using depth, normals and history. Blend misses to local probes or environment lighting. | Move the actor offscreen. Check holes, roughness, trails and history resets. |
| Two rooms, moving lamp and door | Compare baked lightmaps and probes with [SDFGI](https://github.com/godotengine/godot/blob/master/doc/classes/Environment.xml). Budget persistent field updates. Godot's implementation supports moving lights but lacks dynamic occluders. | Hold the door fixed to measure moving-light delay, leakage and camera update spikes. Record moving-door occlusion as unsupported for Godot SDFGI. Keep baked lighting for static scenes. |

Only test ray-traced shadows, reflections or [ray-updated diffuse probes](https://github.com/NVIDIAGameWorks/RTXGI-DDGI)
where the backend exposes acceleration structures and ray queries or tracing.
Include geometry updates and denoising in each comparison. Retain the raster
paths above. Qualify the exact Metal device and shader path independently
of Vulkan or DirectX sample results.

## Editor preview and offline capture

Try a separate [progressive path tracing pipeline](https://github.com/NVIDIA-RTX/RTXPT)
on a pinned scene. Compare raw accumulation and optional learned [Open Image
Denoise](https://github.com/RenderKit/oidn) against a high-sample reference.
Measure time to acceptable detail, fine texture loss and memory. Move the
camera or change a light and check that accumulation restarts. Fall back to
more samples or the raster preview. OIDN documents Apple silicon support.
Blood interop, buffer transfers and combined frame cost remain unverified.

**Evidence links only.** Reuse [M6 rendering](../../../../PROGRESS/matrix.md#cap-render--render-boundary-shader-temporal-and-capture-contracts)
RENDER-GRAPH-002, RENDER-AA-001/002 and RENDER-CAPTURE-001 for pass costs,
history, fallback and captures. Compare on each device under [M7 performance](../../../../PROGRESS/matrix.md#cap-perf--performance-measurement-and-regression-contracts)
PERF-01–03 and PERF-06. These examples add no acceptance requirements.
