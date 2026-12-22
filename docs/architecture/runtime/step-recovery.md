# If a fixed tick cannot finish

**Proposed at P0.2/P0.3 · unverified.** Keep the [pause agreement](../../decisions-made/engine-control.md#pausing-a-live-world).
Use one externally observable result for a fixed tick. Internal phases
can consume earlier work without publishing an incomplete tick to tools.

## One tick, one outcome

1. Start with the [edited door](../tooling/agent-debug.md#paused-door-check)
   at tick 90. Record the last committed observation, assigned inputs for
   91 and 92 and an empty delivery trace. Reserve staging and event space
   before work. Account for pending releases. Refuse before consuming
   input if a required capability or reservation is unavailable.
2. Stage frame 91 and run the declared phases. Tag intermediate results
   with their phase, attempt and cause. No callback can yet publish an
   event, save, device command or outbound effect. A component allowed
   to bypass this boundary cannot qualify for the test.
3. On success publish post-physics state, clock, input cursor, ordered
   events and control result together. One committed delivery at 91,
   frame 92 still pending, still paused. Presentation can follow later.
   Losing the reply or failing to draw cannot repeat the tick.

## Fail after work starts

Inject a fatal failure after reading the input and again after native
state changes, just before publication. Keep the confirmed clock, cursor,
queue, edited door and visible history at 90. Require zero committed
deliveries and no escaped effects. Record the failed attempt separately.
Retry within the [same binding](../tooling/session-design.md#mutations-and-retries)
and require the same failure without entering simulation.

Expose the last confirmed snapshot as such. If the live state may be
damaged, refuse current queries against it, writes, Step and Resume.
Continue only after proving exact restoration of the pre-attempt state,
including native caches, input and event queues, RNGs, leases and pending
effects. Otherwise reload a [compatible checkpoint](../tooling/verification-design.md#run-model)
under a new observation epoch, reject old handles and revalidate the
remaining inputs. Report any lost progress. Stop the run if neither works.
Use a fresh key for a new Step. Compare with an uninterrupted control.

## Broken crossing

At M5, where both are claimed, combine the [support](../simulation/destruction/README.md)
and [travel](streaming/activation.md#commit-once) profiles. Redirect north
to east as prior impacts break the destination bridge. Order redirects
before completions. Resolve current support and route changes before
testing the landing, then sample required water and controller inputs
for the actual location. In this fixture the tick must break the bridge and
keep the player at the source. Require no arrival, hidden floor landing
or stale north activation. Repeat with a 2D one-way walkway.

Fail the tick after the internal break. Readers must still see the
previous committed crossing. A break committed on a *prior* tick stays
broken. Compare route, support query, effect counts and replay. A plain
door test cannot qualify either optional system.

[Jolt's contact overflow](https://github.com/jrouwe/JoltPhysics/blob/v5.2.0/Jolt/Physics/EPhysicsUpdateError.h#L7-L14)
can mean ignored contacts. [Box2D snapshots](https://box2d.org/documentation/group__snapshot.html)
exclude application hooks. Neither result proves full world recovery.

At M5 retain each adapter's failure phase, restored fields, first
divergence and unsupported cases with `VER-REPLAY-002`. At M7 attach
staging peak, restore latency and worst stall to the applicable
[PERF-01–04 report](../performance-design.md#future-contract-tests).
Compare the same build, scene and failure point against a clean run.
One adapter's result cannot qualify another.
