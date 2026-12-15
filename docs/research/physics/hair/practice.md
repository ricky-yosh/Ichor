# What is actually available?

[Comparison](README.md) · [Proposed design](../../../architecture/simulation/hair/README.md)

Source inspection only. A release tag establishes availability. It cannot
establish adoption by another game or a frame budget on Apple Silicon.

## Released engine code

- [TRX 1.12](https://github.com/LostArtefacts/TRX/releases/tag/trx-1.12)
  ships a [braid update with wind, body spheres and bone-length reconstruction](https://github.com/LostArtefacts/TRX/blob/trx-1.12/src/trx/game/lara/hair.c#L377-L477).
  Useful for a tied silhouette. This is the open-source reimplementation's
  behavior. It supplies no evidence of strand friction inside a braid.
- Godot 4.4 exposes [unbranched spring-bone chains](https://github.com/godotengine/godot/blob/4.4-stable/doc/classes/SpringBoneSimulator3D.xml#L4-L12)
  with stiffness, drag and gravity. [Bone-synced colliders](https://github.com/godotengine/godot/blob/4.4-stable/doc/classes/SpringBoneCollision3D.xml#L4-L10)
  act in list order during skeleton modification. This is a practical
  small-rig control. Check sensitivity to collider order at the neck.

## Jolt Hair is worth testing separately

[Jolt 5.7](https://github.com/jrouwe/JoltPhysics/releases/tag/v5.7.0)
includes hair code. Its [own development notes](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Physics/Hair/Hair.h#L21-L34)
list missing detail control and wind, memory overhead and restricted
collision. Treat it as a candidate even if another library drives bodies.
Measure the cost of providing its required world and collision data.

- [Barycentric roots and frames](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Shaders/HairStructs.h#L28-L44),
  [stretch/shear and bend/twist](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Shaders/HairUpdateStrands.hlsl#L16-L68)
  and [weighted render offsets](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Shaders/HairCalculateRenderPositions.h#L5-L16)
  show a useful split between simulated and displayed hair.
- [Teleport](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Physics/Hair/Hair.h#L51-L58)
  restores the default pose with zero velocity. The [world query](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Physics/Hair/Hair.cpp#L124-L151)
  filters to rigid, non-sensor convex hulls. Require a measured adapter
  or report unsupported for moving cloth and other shape classes.
- The release notes report a macOS/iOS hair jitter fix. There is a
  [Metal compute backend](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/Jolt/Compute/MTL/ComputeSystemMTL.mm#L21-L56).
  The [hair tests](https://github.com/jrouwe/JoltPhysics/blob/v5.7.0/UnitTests/Physics/HairTests.cpp#L736-L776)
  include CPU compute but exclude the GPU case under `JPH_USE_MTL`.
  That gap proves neither success nor failure on the target Mac.

## SDK and demo evidence

AMD TressFX provides [guide/follower generation](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdf/src/TressFX/TressFXAsset.h#L69-L84)
and [dynamic-mesh distance fields](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdf/README.md#L40-L47).
Unity's [Enemies demo package](https://github.com/Unity-Technologies/com.unity.demoteam.hair/blob/75a7f4462/README.md#L5-L52)
uses clustering, density, pressure and boundary friction. Its
[promotion kernel](https://github.com/Unity-Technologies/com.unity.demoteam.hair/blob/75a7f4462/Runtime/HairSimComputeSolver.compute#L2180-L2193)
interpolates velocity using the previous simulation detail. Borrow that
test case. Check visible pops and pair crossings independently.

[Next · Audit the learned path](learned.md)
