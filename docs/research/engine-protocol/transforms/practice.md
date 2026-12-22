# How tools move many transforms

[Decision](README.md) · [Profiles compared](layout.md) · [Local trial](method.md)

These are documented product paths and source examples. None measures
Ichor, demonstrates its edit guarantees or dictates its transport.

## Separate the description from the frame

- [Unreal Live Link](https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-in-unreal-engine) connects external applications such as
  Maya. A subject has static data such as the skeleton, then frames.
  Epic's [message API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/LiveLinkMessageBusFramework) includes a transform array and time.
  Latest-frame evaluation makes sense for live poses. It cannot stand
  in for an edit journal. The Message Bus source uses UDP Messaging.
  [Its CBOR settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/udp-messaging-settings-in-the-unreal-engine-project-settings) distinguish standard and host byte
  order. A decoder outside the engine needs the exact profile.
- [OptiTrack NatNet](https://docs.optitrack.com/developer-tools/natnet-sdk) streams tracking data by UDP. Clients
  match IDs in [descriptions and frame data](https://docs.optitrack.com/v2.3/developer-tools/natnet-sdk/natnet-data-types).
  [NatNet 3.0](https://docs.optitrack.com/v3.2/developer-tools/natnet-sdk/natnet-migration-to-natnet-3.0-libraries) moved rigid-body marker data into descriptions.
  Reusing stable information saves repeated work but couples decoding to
  the right description. Invalidate that base when identity changes.

## Choose which data to send, then how to encode it

- Unity's **MeshSync** source shows an [HTTP binary POST](https://github.com/unity3d-jp/MeshSync/blob/53b437ef8fbfc3aa650c5777fa8b92ecb8abf4e8/Plugin~/Src/MeshSync/msClient.cpp#L100-L115)
  carrying a [scene](https://github.com/unity3d-jp/MeshSync/blob/53b437ef8fbfc3aa650c5777fa8b92ecb8abf4e8/Plugin~/Src/MeshSync/msProtocol.cpp#L58-L67) with an
  [entity collection](https://github.com/unity3d-jp/MeshSync/blob/53b437ef8fbfc3aa650c5777fa8b92ecb8abf4e8/Plugin~/Src/MeshSync/SceneGraph/msScene.cpp#L62-L79).
  Its [transform serializer](https://github.com/unity3d-jp/MeshSync/blob/53b437ef8fbfc3aa650c5777fa8b92ecb8abf4e8/Plugin~/Src/MeshSync/SceneGraph/msTransform.cpp#L28-L68)
  can skip unchanged transforms and gate position, rotation and scale
  by presence. Presence alone does not prove change since a given cursor.
  It [rejects protocol mismatch](https://github.com/unity3d-jp/MeshSync/blob/53b437ef8fbfc3aa650c5777fa8b92ecb8abf4e8/Plugin~/Src/MeshSync/msProtocol.cpp#L12-L26).
  This is source evidence from [0.17.3-preview](https://github.com/unity3d-jp/MeshSync/blob/53b437ef8fbfc3aa650c5777fa8b92ecb8abf4e8/package.json#L4).
- [Rerun instance poses](https://rerun.com/docs/reference/types/archetypes/instance_poses3d) include batches of translations,
  quaternions and scales. Its SDK [groups component data in Arrow
  columns](https://rerun.com/blog/column-chunks) by entity path and offers a
  [gRPC sink](https://docs.rs/rerun/latest/rerun/struct.RecordingStream.html#method.connect_grpc). This motivates testing
  column layout separately from transport. Historical logging has
  different ordering and retention requirements from editing.

Borrow the stable scope, explicit versions and batched arrays. Keep
Ichor's own [identity, permissions and recovery rules](../protocol.md).
