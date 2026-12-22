# Who may activate a destination?

[Target](README.md) · [Execution barriers](../execution-design.md) · [Redirect test](../../../research/streaming/teleport.md)

**Proposed protocol.** Keep the current safe area pinned. Separate one
traveller's intent from shared I/O. First resolve the [scoped retry
key](../../tooling/session-design.md#mutations-and-retries). A retry
can join pending work or recover its result. Assign a new sequence only
when accepting a new intent. Increase it per world incarnation, authority,
traveller and travel channel. All clients moving that traveller share
the channel. Bind the destination, cell lifetimes, catalog generation and
persistent change revisions to the intent.

## Prepare privately

Stage the destination and its required neighbours without live spawns,
ticks, callbacks or visible side effects. Verify integrity, schema, IDs
and [saved changes](persistence.md). Prepare the full set together.

- Collision must support the landing and swept first step. Check clearance,
  ownership, layer masks, triggers and transitions to neighbouring bodies.
- Required actors must be unique, initialized and linked to current state.
  Resolve hard references, script prerequisites and required services.
- When the profile requires navigation, prove connectivity and route
  legality for the actual agent. A parsed tile alone is insufficient.

## Commit once

At the pre-step barrier process accepted redirects and withdrawals in
declared order before ready results. East supersedes north even if a
north callback was queued first. Detach only this subscription. Recheck
authority, sequence, epoch, leases, dependencies, edit revisions and
landing against current occupants and this tick's staged support and
route changes. Reject obsolete completions at every
publication point. Cancellation may leave physical work in flight.

Stage gameplay state, ownership, movement and destination leases as a
unit for this tick's systems. Retain the source until the [tick commits](../step-recovery.md#broken-crossing).
Then expose the new playable state, transfer leases without a gap,
reset interpolation and emit arrival once. A refused move retains the
source and reports retry, timeout or failure. The tick itself can succeed.
A redirect after a committed move is a new trip.

## Late work after a handoff

World recreation changes the epoch. Authority transfer closes the old
writer at a barrier and changes the authority generation. Reject both
kinds of stale callback, even for the same destination. Recover only
committed state under the [declared save policy](persistence.md).
A previous volatile session cannot resume a trip by retrying its old
key. Follow [session retry rules](../../tooling/session-design.md#mutations-and-retries).

Record accepted intents, committed ticks, holds and failures for
[replay](../../simulation/integration-workflow.md). Replay those decisions,
staging ahead or waiting between steps. Never derive them from worker
order. When networked the authority controls admission. A client loading
a proxy grants no movement or access rights.

[Next · What may be reclaimed?](residency.md)
