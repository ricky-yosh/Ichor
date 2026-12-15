# Streaming choices and evidence

[Shipping target](../../architecture/runtime/streaming/README.md) · [Three comparisons](fixtures.md) · [Progress](../../../PROGRESS/streaming.md)

**Recommendation for review.** Ship a game-aware loader with conventional
distant representations. Treat preparation as speculative and activation
as an authoritative game event. Qualify each dimension and target
separately. There are no Ichor measurements.

| Area | Start with | Prototype or reconsider when |
| --- | --- | --- |
| [Partition and demand](partition.md) | Signed chunks and cells, a safety ring, explicit portal and travel requests | Add velocity prediction if fewer late arrivals outweigh wasted reads. Subdivide hotspots if admission spikes remain. |
| [Edges and precision](terrain.md) | Shared edge data, local frames, independent physics and route checks | Test higher precision or multiple simulation origins if rebasing causes jitter, broken constraints or distant-player conflicts. |
| [Memory](lifetime.md) | Reserve transition peaks, bound queues, pin required state and trim optional detail first | Replace simple recency with cost-aware eviction if revisits churn. Try platform I/O only if reads or decoding dominate. |
| [Persistence](storage.md) | Cooked base plus game-owned changes and checkpoints | Prefer cell snapshots for dense rewrites if restore latency or migration cost dominates. Preserve cross-cell atomicity either way. |

**Defer** automatic repartition, a storage engine choice and learned
prediction. The design works without virtualized geometry. Reopen
individual choices on [matched traces](costs.md) with fewer misses,
lower peak cost or better detail under the same correctness constraints.
A render-only win cannot qualify gameplay.

The linked notes distinguish released game and engine source, sample
code, documentation and proposed rules. No library or vendor is selected.

[Next · Compare loading policies](partition.md)
