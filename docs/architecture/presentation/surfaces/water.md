# From a bank to the ocean

[Target](README.md) · [Simulation field](../../simulation/water.md) · [Evidence](../../../research/surfaces/water.md)

**Proposal.** Cook the shore, base level, depth, flow, wet mask and
conservative displacement bounds from the same revision as gameplay.
Give artists control of absorption per metre, scatter tint, roughness,
foam reach, wave direction, fetch and wake response. Separate the
playable envelope from cosmetic frequency bands. Bound their offset at
swimmers and shore contacts. Keep a readable current and bank even
when every optional band is absent.

## Choose geometry by reach

- **Small or stylized.** A clipped plane or authored strip with animated
  normals, sky colour and a bank mask gives a low-cost base.
- **Local.** Loft a river ribbon along the grade. Interpolate width,
  level and velocity. Use clipped basins with islands for lakes. Cook
  one shared transition at a confluence, with matching heights, flow
  coordinates and one surface owner. Treat a waterfall as a separate
  sheet with explicit entry and exit volumes.
- **Open sea.** Extend a coarse horizon with camera-centred rings of
  increasing spacing. Anchor phase in world coordinates across rebases.
  Fade unresolved waves into normals and roughness. Stitch and morph
  shared edges. Try analytic waves before spectral bands. Keep separate
  view coverage while sharing compatible fields.

Use [streamed borders](../../runtime/streaming/seams.md) for depth and
shore distance. Generate foam on the wet side from shallow depth and
breaking crests. Advect and decay optional wakes from committed contact
events. Keep world coordinates continuous across tiles. Fall back to the
bank mask when history is invalid.

**Native 2D.** Clip ripples and coloured depth layers to polygons or
tiles. Split sprites at an authored waterline, mirror only eligible
layers and use flow to animate foam. Keep pixel anchors, parallax,
lighting masks and painter order. No depth buffer or ocean grid required.

[Next · Trace light through water](transport.md)
