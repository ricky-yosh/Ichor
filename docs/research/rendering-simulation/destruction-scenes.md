# Three scenes that define destruction

[Architecture](../../architecture/simulation/destruction/README.md) · [Alternatives](destruction.md) · [Impact measurements](destruction-costs.md)

**Proposed, unverified.** These are small, inspectable game rules for
testing causality. Their counts and thresholds carry no physical units or
product limits. Run each scene headlessly, then replay with the
[M6 visible rubble checks](../../../PROGRESS/destruction.md#m6-visible-rubble).

## A. The 2D wall

In a top-down room, a wall separates two doors. Apply a scripted damage
event at tick 60. A crack appears but collision and the blocked route remain.
At tick 120 remove the center section. The 1.5-tile gap admits a one-tile
actor and rejects a two-tile actor. Pin clearance tolerances below the
margin. Check shape sweeps, routes and reachable cells on both sides of
the commit, with a synchronous planner here. Scrape the exposed edges in both
directions. No snag, phantom collider or crossing through the intact ends.

Compare an authored opening with an equivalent live polygon cut. Then shift
the cut off the authored seam and cut the surviving piece again. A fixed
swap cannot pass that variant. Replay a duplicate command, a tangential cut
and a stale result. Require one outcome per accepted edit and no unintended
revision, debris or event on rejection. Reload the cracked and opened saves.

To exercise support in native 2D, turn the wall into a side-view arch
with one anchored end on each side. Remove one end, then the other.
Under a reachability rule the span stays attached after the first change
and falls as a planar compound after the second. Check the landing and
one-way platforms from above and below.

## B. The 3D gallery

Two anchored column clusters share a deck. At ticks 60, 120 and 180 send
distinct unit damage events to one connection with three health points.
Expect remaining health 2, 1, 0. The first two leave the deck attached.
The third loses that connection without breaking the other directly.

Use an explicit fixture rule. Six load tokens divide equally over the two
supports. The surviving connection tolerates four. On loss of its neighbor,
its demand rises from three to six while it still reaches an anchor.
Record overload at tick 180 and release the deck at 181 under a one-wave
delay. With four total tokens it holds. A connectivity-only control stays
attached in both cases. These distinguish local damage, support reachability
and redistribution. A continuous stress model needs its own calibrated
reference, never a score for imitating token arithmetic.

Check the causal chain, released cluster membership, poses and first
contacts. Save between waves. After restore the pending release happens
once. Repeat with a detached cluster that breaks again on landing. In a
separate variant, cut a surviving beam twice across new planes. Test
interior caps, mass, surviving attachments and collision after reload.

## C. The blocked district

At tick 120 remove the anchors of a 3D concourse spanning four stream
cells. Sweep 8, 32 and 128 modules of 32 authored leaves. The largest
burst has 4,096 candidate pieces. Record how many move. Target two
overlapping obstacles on the short route, each sufficient to block it.
Require a narrow side passage for the small agent only and a clear long
detour for both. Pin obstacle regions, actor sizes and clearance probes.

The short route must close as soon as occupied, even with navigation work
delayed. Both agents can take the detour. Clearing only one of two overlapping
blockers must leave the short route closed. After full clearance, allow
manual passage. Keep the shortcut out of guidance until a fresh navigation
update. Use the [two-piece trace](../surfaces/rubble.md) as a separate
control with fixed landing and clearance ticks. Compare against independent shape sweeps
and a full navigation rebuild. Enforce the same queries after settling,
compaction, cell eviction, cold load, waking a pile and, in a network
profile, late join. Branch clearance tests from the same blocked checkpoint.

Run a counterpart with native 2D tile regions and contours. Never infer its
cost or correctness from 3D. Disable debris, dust and audio in both. The
same obstacles, ordered gameplay events and routes must survive.

### Can the world keep accumulating rubble?

Repeat the eight-module collapse in 32 distinct districts, retaining two
mandatory blockers per site. Stream each out. With a test reservation for
64 blockers, reject admission of site 33 before triggering it. Evict none
of the first 64 to make room. Restart and inspect every site. Wake and
clear both blockers in half the districts, reclaim capacity and refill
those sites. Repeat 16 cycles. Compare each compacted checkpoint and
route with the individual-body reference. This exercises persistent growth
and churn separately from the peak burst.

For this test, checkpoint after each refill. Retain the last two cycles
of gameplay deltas and command outcomes. Before expiring older entries,
require acknowledgement or mark lagging consumers for resnapshot.
Retry a retained command and an expired one. Expect the prior outcome
or an explicit stale response, respectively, with no new damage. Keep
live lineage, pending work, migration data and the independent replay
artifact. This fixture policy leaves tool-session retention unchanged.

[Next · Measure the impact and the work that follows](destruction-costs.md)
