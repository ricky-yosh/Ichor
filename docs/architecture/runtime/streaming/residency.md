# Admit work that can finish safely

[Target](README.md) · [Budget evidence](../../../research/streaming/lifetime.md) · [Pressure case](../../../research/streaming/teleport.md)

**Proposal.** Reserve bytes for the transition peak before committing to
a destination. Count unique backing allocations once. Include the live
source, destination dependency closure, dirty state, shared products,
compressed reads, decompression, upload scratch, physics and navigation
builds, retired generations, queues and renderer leases. Reconcile
estimates before growth. A cancellation frees a reservation only when
the underlying allocation can actually be reused.

## Bounded queues

Cap outstanding bytes and jobs, plus work per tick for decode completion,
registration, link updates, GPU uploads and teardown. Spread preparation
across frames. Bound final publication separately. A fast read followed
by a long actor-registration stall still fails. Schedule safety work by
deadline, reserve progress for saving and retirement, then budget
refinement and prediction. Set finite request deadlines and expose
starvation. A late consumer joins shared work without duplicating it.

## Pressure order

1. Stop speculation. Trim unpinned expired products, then optional visual
   detail while retaining a legal [coarse view](../../presentation/geometry/streaming.md).
   Compare recency with reload cost, bytes actually freed, reuse distance
   and dependency fan-out. Bound idle caches.
2. Ask the authority to retire regions outside demand at a barrier.
   Keep actors involved in play, required neighbours, outstanding edits,
   rollback state and referenced resources pinned. Wait for
   [durable handoff](persistence.md), world readers, workers and the last
   consuming GPU fence before recycling storage.
3. If protected sets still cannot fit, limit new work, expose the
   shortfall and wait within the declared timeout or reject the trip.
   Preserve the last safe world. Memory pressure never directly despawns
   a live actor or authorizes a partial swap.

If the device loses render resources, withdraw visual readiness, retain
authoritative state and recover through the [render lifecycle](../../presentation/rendering-design.md).
Keep a loading cover until there is a valid view. Score lost coverage
separately from gameplay readiness.

[Next · Evict without losing an edit](persistence.md)
