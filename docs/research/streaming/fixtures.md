# Three streaming fixtures

[Target](../../architecture/runtime/streaming/README.md) · [Evidence](README.md) · [Timing and budgets](costs.md)

**Proposed, unregistered.** Run each case as native XY tile chunks
and XZ world cells with Y up in 3D. Use 64 × 64 one-metre tiles or
64 m square cells for the comparison. These sizes are fixture inputs.
Begin at tick 0. Use 60 fixed steps per second and one snapshot after
each step. Scripted arrivals at tick T enter before T's admission barrier.
Observe the first queries and effects inside that tick.

1. [Cross at speed](crossing.md) with mixed detail, negative coordinates,
   an origin shift and an intentionally late neighbour.
2. [Redirect north to east](teleport.md) with delayed work and a hard
   transition cap. Play safely before full detail arrives.
3. [Edit and return](return.md) after a failed write, real retirement and
   a cold restore. Challenge identity, references and duplicate effects.

## Controls for every run

Pin source, package, manifest, generator, seed, revisions, save branch,
input and view tracks, adapter versions, collision filters, agent sizes,
expected masks, capacities and deadlines. Keep both a hand-checked
semantic oracle and an all-resident reference without eviction. Use the
same visual target, conventional levels and [coverage checks](../geometry/checks.md).
Record extra reference memory outside candidate comparisons.

Run simulation first with presentation disabled. Replay through the same
backend with CLI inspection and a GUI observer. Compare authoritative
tick hashes, contact and route results, moves and ordered effect IDs.
Pin commit ticks for replay. An intentionally blocked case has its own
expected trace. Compare successful arrivals against the resident world
at equivalent gameplay steps. For each case pin the applicable profile
and its expectations. A server skips only the visual assertions.

Use controlled delays for ordering proofs. Independently run real cold
and warm I/O for performance. Save the request timeline, byte ledger,
per-view decisions, first divergent tick or frame and adjacent captures
under the [verification workflow](../../architecture/tooling/verification-design.md).

[Next · Start at a border](crossing.md)
