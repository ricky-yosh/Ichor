# Persistent rubble and safe routes

[Destruction](README.md) · [District test](../../../research/rendering-simulation/destruction-scenes.md#c-the-blocked-district)

**Proposed, unverified.** Classify pieces by what players can still do
with them. If a piece can block, carry weight, take damage, be moved or
be collected, retain the required state until an explicit game action or
lifecycle rule changes it. Visibility, distance and sleep cannot remove it.

## After landing

- Keep detached bodies dynamic through first contacts. At declared rest
  thresholds and dwell time, sleep them. Optionally replace a settled group
  with a cheaper static compound. Retain member IDs, local poses, damaged
  interfaces and interaction mapping. Check walkable tops, gaps, headroom,
  slopes and per-agent clearance against the original. Reject a lossy merge.
- On a new hit or support change, restore affected members before resolving
  it. Swap collision ownership at one boundary. Clearing one member removes
  only its contribution. Keep one authoritative owner across stream cells,
  with versioned boundary links and obstacle records. If dependencies are
  absent, load them or defer the affected operation. Eviction cannot create
  a free passage, a new anchor or a duplicate on return.
- Reserve capacity for mandatory bodies, contacts, wake-up and dirty regions.
  Shed optional effects first. Use prevalidated group proxies only where
  interactions survive. Reject unsupported profiles before play. Report an
  unexpected capacity failure and preserve the last coherent state.

## While paths catch up

Publish a revisioned occupancy change covering old and new footprints with
each collision change. Invalidate intersecting paths. Check new routes,
cached paths and the next movement segment against current obstacles.
Include swept motion for moving hazards. Use native tile or polygon clearance
in 2D and surface, height and traversal constraints in 3D. A game-owned
planner can consume this same change stream.

Rebuild dirty regions in the background. Discard stale results. Keep a
conservative guard on automated routing until a matching update covers
the region. Return pending or replan while uncertain. Once every blocker
clears, manual movement follows current collision even while guidance
is pending. Check the [visible opening](../../../research/surfaces/openings.md)
against both observations.
Test saturation, stale completions and a footprint larger than the provider
limit. Detour illustrates [fallible requests](https://github.com/recastnavigation/recastnavigation/blob/9f4ce644/DetourTileCache/Source/DetourTileCache.cpp#L358-L418),
[bounded tile coverage](https://github.com/recastnavigation/recastnavigation/blob/9f4ce644/DetourTileCache/Include/DetourTileCache.h#L60-L75)
and [deferred updates](https://github.com/recastnavigation/recastnavigation/blob/9f4ce644/DetourTileCache/Source/DetourTileCache.cpp#L523-L627).
For that revision, span nine tiles against its eight-entry touched list.
Require subdivision or explicit fallback with all nine guarded. No
navigation library is selected.

## What can disappear?

Derive dust, purely visual shards, decals and audio cues from committed
events. Rate-limit or drop them independently. Exclude them from gameplay
contacts, saves, support and route queries. AI hearing, damaging fragments
or gameplay smoke need separate authoritative events or state. Verify
the same gameplay trace with every presentation consumer disabled.

[Next · Save and replicate](continuity.md)
