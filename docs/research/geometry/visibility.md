# When rejection earns its cost

[Decision table](README.md) · [Conservative rules](../../architecture/presentation/geometry/visibility.md)

## Released practice

Quake III [rejects whole subtrees against frustum planes](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/renderer/tr_world.c#L356-L414)
and [renders a mirror with new view parameters](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/renderer/tr_main.c#L904-L955).
Godot 4.5 [combines layer, frustum and occlusion checks](https://github.com/godotengine/godot/blob/4.5-stable/servers/rendering/renderer_scene_cull.cpp#L2816-L2846)
and [builds light-specific planes](https://github.com/godotengine/godot/blob/4.5-stable/servers/rendering/rendering_light_culler.cpp#L227-L295).
Its [shadow query](https://github.com/godotengine/godot/blob/4.5-stable/servers/rendering/renderer_scene_cull.cpp#L2394-L2415)
uses a spatial index with [incremental maintenance](https://github.com/godotengine/godot/blob/4.5-stable/servers/rendering/renderer_scene_cull.cpp#L4154-L4161).
Its [CPU occlusion buffer](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/occlusion_culling.rst#L50-L108)
trades work for hidden geometry even with a depth prepass. Native 2D has
[canvas clipping](https://github.com/godotengine/godot/blob/4.5-stable/servers/rendering/renderer_canvas_cull.cpp#L242-L256)
and [separate light blockers](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/2d/2d_lights_and_shadows.rst#L40-L60).

## What to measure in Ichor

| Method | Likely win | Losing case and fallback |
| --- | --- | --- |
| Flat bounds scan and frustum | Few objects, most moving, cheap contiguous tests | Many sparse views repeat the scan. Compare indexed candidates against the same planes. |
| Grid or bounding volume hierarchy | Grid for uniform chunks, hierarchy for irregular city blocks. Skip whole subtrees. | Large objects touch many cells. Deduplicate IDs. Count updates, refits, rebuilds and degraded trees. Keep a scan for dense leaves. |
| CPU opaque proxies | Solid blocks hide many expensive submissions | Oversized proxies hide doors. Underfill silhouettes, invalidate on edits and skip on open ground. |
| Hierarchical GPU depth | Dense opaque scenes with GPU draw generation | Count pyramid traffic, barriers and second pass. Keep results on GPU. Skip if late work or attachment stores erase savings. |
| Terrain horizon | A long crest hides many far patches | Flat field, aerial view or fragmented cover. Skip when proof fails or bins cost more than draws. |

**Experimental evidence.** NVIDIA's [two-pass sample](https://github.com/nvpro-samples/vk_lod_clusters/blob/5da505b45074243de8656f8f05ae63b64cec2211/docs/raster_twopass_culling.md#L29-L66)
retests against new depth. A [Proland port](https://github.com/Scrawk/Proland-To-Unity/blob/c45d417a32490108a27d90fcebd0c524021e875e/Assets/Proland/Scripts/Terrain/TerrainNode.cs#L283-L405)
compares box elevation against horizon bins. Neither proves safe rejection
for edited terrain. Plot paired costs against hidden coverage per view,
including when earlier stages already removed the same work.

[Next · Detail and batching](lod.md)
