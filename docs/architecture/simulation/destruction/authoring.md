# Author a break and explain its cause

[Destruction](README.md) · [Typed authoring](../../tooling/agent-authoring.md) · [Content](../../delivery/content-design.md)

**Proposed, unverified.** Start in code with a versioned recipe and
component referencing an `AssetId`. Register policies for allowed hits,
load transfer, cut classes, lost material, gameplay pieces, effects and
fallbacks. A project can build, inspect and exercise this path headlessly.

## Artist workflow

Import a drawing, tile layer or mesh. Draw or generate seams, group pieces,
paint strengths and anchor regions, and mark persistent debris. Inspect
the hierarchy beside the actual support graph. Preview interior materials,
collision, clearance for different actors and which pieces will wake.
Scrub a scripted hit sequence in an isolated world. Highlight the first
lost bond and the affected route. Compare revisions, undo the authoring
edit and replay from the same starting state.

Save the editable source, units, transforms, stable keys, material rules,
generator settings, seeds and pinned tool/input hashes. Cook dimension-
specific pieces, bonds, proxies, bounds and source mappings. Report
invalid shapes, unanchored islands, budget overflow and changed identities
before adoption. A regenerated region with no stable correspondence needs
a migration or explicit incompatibility. Keep simulation debris out of
the source asset.

## Agent workflow

Use the [shared CLI and JSON-RPC catalog](../../tooling/agent-discovery.md).
Expose the artist's seam, grouping, anchor, material and persistence edits
as typed operations. A selection in the viewport resolves to the same
piece keys an agent can query. For example, investigate why the gallery
fell. These abbreviated calls illustrate proposed fields only.

```sh
ichor agent catalog discover --json --namespace state --projection summary
ichor agent state inspect --json --target world:w4 --objects live:w4:e17:g2 \
  --paths destruction.bonds,destruction.pending,destruction.causes
```

1. Read a consistent, paged observation. Request topology revision, member
   keys, health, demand versus capacity, supporting path, pending wave,
   blocker and navigation revisions, event causes and budget counters.
2. Plan a project edit raising the surviving connection's capacity from
   four to six via a typed component override. Inspect the resolved IDs,
   diagnostics and digest. Apply through `author.batch.plan` and
   `author.batch.apply` with the required revision, generation and retry
   key. Reject stale plans atomically. On an acknowledgement loss, retry
   the same request. The open panel shows one committed diff and preserves
   focus and camera.
3. Run the same three hits in a fresh preview pinned to the new revision.
   Compare the trace and route probe. The surviving connection now holds.
   Keep import, cooking and generation adoption separate from document edits.
   Explicit world commands need capability and full live observation.
   Never let a project edit implicitly damage a running game.

[Next · Sequence the checks](../../../../PROGRESS/destruction.md)
