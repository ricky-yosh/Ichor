# Conventional detail is a serious control

[Decision table](README.md) · [Selection rules](../../architecture/presentation/geometry/lod.md)

**Released practice.** Quake III [selects model levels by projected radius](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/renderer/tr_mesh.c#L162-L219).
Godot 4.5 documents [automatic import and artist control](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/mesh_lod.rst#L24-L40),
[skinning artifacts](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/mesh_lod.rst#L92-L100)
and [resolution, field of view and shared MultiMesh levels](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/mesh_lod.rst#L172-L201).
One instance near the camera can keep a whole batch expensive.

| Option | Spend less on | What can get worse |
| --- | --- | --- |
| Hand-authored mesh chain | Drawn geometry with control over outlines, joints and breakpoints | Artist time, manual updates and drift between levels |
| Generated reductions | Repeated authoring across a large library | Cook cost, small holes closing, broken seams and pose error |
| Instancing by level | CPU submission and redundant state | Too many small draws or too many invisible instances in a large draw. Geometry and overdraw may stay high. |
| Merged distant proxy | Draws and triangles for a block | Larger bounds hide fewer objects. Edits invalidate a larger bake. |
| Single or multi-angle impostor | Far trees and repeated silhouettes | Atlas bytes, fill, wrong parallax, rotating normals, shadow and view switches. Retain a mesh outside tested angles. |

**Methods.** Garland and Heckbert's [quadric simplification](https://doi.org/10.1145/258734.258849)
approximates surface error. [meshoptimizer](https://github.com/zeux/meshoptimizer/blob/67a14bf4845963b35b67f857234ab3baf62260d9/README.md#L556-L605)
exposes error and attribute controls. Neither certifies a feature survives
at a given pixel size. Compare silhouette and motion against the source.

Godot shows [merged proxies and sprites](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/visibility_ranges.rst#L28-L44),
[hysteresis and blending](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/visibility_ranges.rst#L108-L128)
and [dither noise](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/visibility_ranges.rst#L225-L245).
Test thresholds first. Fading adds overlap and sorting or grain.
Morphing needs compatible correspondence. Check every option with
history disabled and a moving shadow.

[Next · What virtual geometry adds](virtual.md)
