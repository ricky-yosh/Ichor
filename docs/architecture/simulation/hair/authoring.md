# Author a groom and diagnose a bad lock

[Hair motion](README.md) · [Content generations](../../delivery/content-design.md) · [Shared authoring](../../tooling/agent-authoring.md)

**Proposal.** Game code registers typed groom assets and attaches an
instance to a character by asset and skeleton IDs. The same descriptors
drive import, validation, the panel and [CLI discovery](../../tooling/agent-discovery.md).
A game can generate curves in code or import them without opening the GUI.

## What survives a rebuild?

1. Keep editable rest curves, units, axes, scale, persistent strand and
   group keys, parting regions, pin and tie locations, braid crossings,
   scalp mesh revision and rig, plus generator version, seed and input
   hashes. Store authored overrides separately from computed defaults.
2. Bind each root to a stable scalp surface patch, a triangle in that
   revision, barycentric weights, offset and rest frame. Skin the patch
   with the actual pose and morphs. Transport its orientation without
   flipping on mirrored seams. Use the last valid frame for a transient
   degenerate triangle and report it. Reject an invalid initial binding.
3. Cook guide samples by arc length, rest lengths, curvature and twist,
   radii, mass and response curves. Store nested guide sets, parent maps
   and weighted follower offsets in local frames. Restrict weights by
   part, lock and weave. Keep a stable binding surface across render mesh
   changes. Require an explicit remap or rebind on topology changes.

## One edit from either client

In an isolated shoulder-brush preview, select a clipping curl. An agent
can locate the same failure through illustrative [inspection](../../tooling/agent-discovery.md)
fields. These commands describe a proposed surface.

```sh
ichor agent catalog discover --json --namespace state --projection summary
ichor agent state inspect --json --target world:w4 --objects live:w4:e17:g2 \
  --paths hair.bindings,hair.worstContact,hair.activeGuides,hair.resetReason
```

Inspect the named follower, contributing guides, root error, collar proxy
age, penetration and tick. Overlay the same samples in the panel. Inspect
pair overflows, solver residuals, transition delay, timing and memory by
group. Change the group's contact radius from 3 to 4 mm and compare
clipping and hovering on the identical clip. Expose guide
placement, pin falloff, compliance, curl retention, twist, damping, wind
response, friction, collision masks and detail overrides the same way.

Use `author.batch.plan` and `author.batch.apply` for project edits with
revision, content generation, digest and retry key. A stale edit leaves
the project unchanged. Rebuild as a pinned job and adopt separately.
The open panel shows one committed change. Preview overrides stay local
to the named session. Return sampled diagnostics and authorized capture
artifacts on demand, never RPCs per particle.

[Next · Advance the simulation](motion.md)
