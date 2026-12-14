# Decals that stay on their receivers

[Target](README.md) · [Comparisons](../../../research/surfaces/decals.md) · [Reload test](../../../research/surfaces/marks.md)

**Proposal.** Author a bounded footprint, mapping space, permitted
receivers and layers, angle and depth limits, material channels,
opacity, draw order and [lifetime and importance](marks.md).

## Attach once

- **World projection.** Clip a shallow volume to eligible terrain or
  wall samples. Reject back faces, grazing angles, forbidden materials,
  intervening surfaces and objects outside the intended receiver set.
  A passing actor cannot inherit a painted road. Evaluate one world
  mapping across [shared edges](../../runtime/streaming/seams.md), with
  matched mip borders and one contribution per mark per covered sample.
- **Local attachment.** Store a rigid patch or a restricted projector
  in receiver space. For deformation, bind to a stable surface chart
  or cooked triangle and barycentric mapping that follows skinning.
  Qualify correspondence across mesh levels and asset revisions. Without
  a valid remap use a declared receiver cue or flag an unresolved binding.
  Never snap to the nearest unrelated triangle.
- **Native 2D.** Clip a sprite or tile overlay to the receiver mask
  in its layer, using the same local anchor, flip, pixel grid and
  parallax. Preserve painter order when batching.

## Compose before lighting

Order eligible contributions by authored layer, then order, then stable
ID ascending. Resolve a shared list for mesh and projected marks.
Apply source-over in linear colour with effective coverage. Interpolate
enabled scalar channels toward the authored value. Transform normals
to a common frame, blend and renormalize with a safe zero-length guard.
Add masked emission once. Preserve disabled channels, silhouette,
coverage and collision. Require consistent results in reflection views.

Start with opaque receivers. Qualify transparent and displaced receivers
separately for depth, motion and [transport](transport.md). A foam
texture on a wave belongs to the water surface.

[Next · Stream and budget marks](marks.md)
