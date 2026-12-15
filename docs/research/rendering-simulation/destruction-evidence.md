# Destruction precedents and their limits

[Comparison](destruction.md) · [Scene tests](destruction-scenes.md)

## Released game and engine code

- [Doom 3](https://github.com/id-Software/DOOM-3/blob/master/neo/game/BrittleFracture.cpp#L246-L284)
  prepares shards and neighbors at spawn. Historical timing option only.
- [Cataclysm: DDA 0.H](https://github.com/CleverRaven/Cataclysm-DDA/releases/tag/0.H-RELEASE)
  uses [neighbor support and probabilistic cascading collapse](https://github.com/CleverRaven/Cataclysm-DDA/blob/0.H-RELEASE/src/map.cpp#L3674-L3756)
  and [serializes terrain and furniture](https://github.com/CleverRaven/Cataclysm-DDA/blob/0.H-RELEASE/src/savegame_json.cpp#L4604-L4690).
  This establishes a tile-world precedent. It leaves stress prediction,
  moving rubble and route consistency for Ichor to prove.
- [Luanti 5.18.1](https://github.com/luanti-org/luanti/releases/tag/5.18.1)
  [turns a node into a falling entity](https://github.com/luanti-org/luanti/blob/5.18.1/builtin/game/falling.lua#L333-L351),
  [serializes node metadata](https://github.com/luanti-org/luanti/blob/5.18.1/builtin/game/falling.lua#L145-L165)
  and can [place the node again](https://github.com/luanti-org/luanti/blob/5.18.1/builtin/game/falling.lua#L221-L234).
  This shows a 3D handoff between moving and settled representations.
  It leaves arbitrary compound shapes and exact moving restores open.

## Engine and SDK evidence

**Unreal Chaos.** SideFX's Unreal integration builds Geometry Collections
with [clusters and convex collision](https://github.com/sideeffects/HoudiniEngineForUnreal/blob/f4c41dd40/Source/HoudiniEngine/Private/HoudiniGeometryCollectionTranslator.cpp#L154-L260).
It transfers [damage thresholds](https://github.com/sideeffects/HoudiniEngineForUnreal/blob/f4c41dd40/Source/HoudiniEngine/Private/HoudiniGeometryCollectionTranslator.cpp#L786-L850)
and [size-specific damage and collision settings](https://github.com/sideeffects/HoudiniEngineForUnreal/blob/f4c41dd40/Source/HoudiniEngine/Private/HoudiniGeometryCollectionTranslator.cpp#L930-L980).
The [reverse translator](https://github.com/sideeffects/HoudiniEngineForUnreal/blob/f4c41dd40/Source/HoudiniEngine/Private/UnrealGeometryCollectionTranslator.cpp#L833-L950)
exports cluster and threshold attributes. Borrow this artist-facing
hierarchy and inspect collision at each size.
This integration alone cannot establish accumulation, save fidelity or
network behavior. [Epic's overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/destruction-overview)
was inaccessible during review (HTTP 403).

**NVIDIA Blast.** Compare [fracture authoring](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h#L377-L428)
with the [support graph](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/include/lowlevel/NvBlastTypes.h#L217-L250),
[bond health](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/include/lowlevel/NvBlast.h#L697-L718)
and [applying fracture commands before splitting actors](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/include/lowlevel/NvBlast.h#L837-L915).
That split can use existing pieces. The [stress extension](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/include/extensions/stress/NvBlastExtStressSolver.h#L42-L114)
turns node loads into fracture commands using compression, tension and
shear limits. It warns that graph reduction can interlock actors. Compare
reduced and full graphs. A [family serializer](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/include/extensions/serialization/NvBlastExtLlSerialization.h#L100-L115)
alone gives no versioned game-save guarantee. The [build instructions](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d/blast/README.md#L5-L14)
cover Windows and Linux x86-64. Neither integration establishes a shipped
game configuration or native Apple performance.

## What the samples and research actually show

- **2D.** [Box2D's compound split](https://github.com/erincatto/box2d/blob/v2.4.1/testbed/tests/breakable.cpp#L47-L136)
  separates existing shapes after an impulse. [Chipmunk's slice demo](https://github.com/slembcke/Chipmunk2D/blob/f2f3d662/demo/Slice.c#L29-L111)
  clips polygons and derives new mass, moment and velocity. [One-sided edges](https://github.com/erincatto/box2d/blob/1b7aa840/docs/collision.md#L165-L181)
  also need correct adjacency.
- **3D.** [EzySlice](https://github.com/DavidArayan/ezy-slice/blob/073efdcaf/README.md#L12-L20)
  demonstrates a plane cut on convex meshes. [Fracture Modes](https://github.com/sgsellan/fracture-modes/blob/bdf5051fb0d7/README.md#L42-L96)
  projects an impact into precomputed tetrahedral modes. FractureRB uses
  [boundary-element crack analysis](https://github.com/david-hahn/FractureRB/blob/47f8bdde/src/FractureBEM.h#L64-L105)
  and [level-set segmentation](https://github.com/david-hahn/FractureRB/blob/47f8bdde/src/FractureRB_fragments.cpp#L26-L58).
  None establishes bounded repeated cuts with game-ready collision.
- **Structural failure.** OpenSees [checks strain, damage or limit states](https://github.com/OpenSees/OpenSees/blob/04ed155cffe8/SRC/recorder/RemoveRecorder.cpp#L898-L948)
  and [updates masses and removes elements](https://github.com/OpenSees/OpenSees/blob/04ed155cffe8/SRC/recorder/RemoveRecorder.cpp#L780-L813).
  Use this kind of structural analysis as a reference. [AMD FEMFX](https://github.com/GPUOpen-Effects/FEMFX/blob/95cf65673/README.md#L1-L30)
  models deforming tetrahedra with stress-driven fracture and plasticity on
  CPU. Compare the extra deformation fidelity against a bond model on a
  small loaded frame before considering runtime coupling.

[Next · Separate damage from support failure](../../architecture/simulation/destruction/support.md)
