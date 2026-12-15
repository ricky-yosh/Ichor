# Where to load next

[Choices](README.md) · [Ichor demand](../../architecture/runtime/streaming/partition.md)

## Released code

[OpenMW 0.49 predicts player position](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/apps/openmw/mwworld/scene.cpp#L1144-L1172)
from motion and a configured horizon. It also considers the exterior
grid, teleport doors and fast travel. [Preloading a cell](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/apps/openmw/mwworld/cellstore.cpp#L751-L772)
can list IDs separately from loading references. These mechanisms do
not prove a collision-safe teleport under cancellation.

[Tiled's infinite-map format](https://github.com/mapeditor/tiled/blob/f4cf20334fff807814de843c6d8fca7caa2fd2b1/docs/reference/json-map-format.rst#L169-L198)
gives chunks tile coordinates, dimensions and a negative-origin example.
Godot 4.5 documents a [signed 16-bit serialized tile range](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/TileMapLayer.xml#L8-L11)
and [separate physics and drawing quadrants](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/TileMapLayer.xml#L314-L322).
Keep Ichor's world address independent of local tile encoding and batch size.

## Other precedents

- Unity's [Entities samples](https://github.com/Unity-Technologies/EntityComponentSystemSamples/blob/5f77d4d2ac20d9367506e2ec49bd5618cd21756c/EntitiesSamples/Assets/Streaming/SceneManagement/README.md#L9-L28)
  demonstrate section controls, cross-section references and loading
  volumes. They illustrate authored triggers, with no shipped latency claim.
- For [Epic World Partition](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine)
  the inspected sources were third-party archives of UE 5.6 documentation.
  [Streaming sources](https://github.com/yarnovo/unreal-engine-knowledge-graph-mcp/blob/e91f715a0456ce2b40ac7ee4fcf1445d4cc5807b/sources/docs/documentation_zh-cn_unreal-engine_world-partition-in-unreal-engine.md#L248-L310)
  include teleport demand, priorities and loaded versus activated states.
  [HLOD](https://github.com/yarnovo/unreal-engine-knowledge-graph-mcp/blob/e91f715a0456ce2b40ac7ee4fcf1445d4cc5807b/sources/docs/documentation_zh-cn_unreal-engine_world-partition---hierarchical-level-of-detail-in-unreal-engine.md#L19-L27)
  describes static proxies for unloaded cells. Ichor can reuse its
  [existing conventional path](../geometry/lod.md).

## Which wins?

Uniform rings are cheap to reason about and robust on reversals, but
waste bytes behind walls. Velocity corridors spend farther ahead at the
risk of wasted reads after turns. Authored room graphs avoid loading
floors behind locked portals but need reliable reachability metadata.
Combine a conservative ring with explicit destinations. Test prediction
on [route A](crossing.md) at equal memory and measure bytes never used.

[Next · Boundaries and precision](terrain.md)
