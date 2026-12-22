# Input

Ichor separates platform device events, normalized controls, action maps, and the timestamped input frame consumed by each simulation tick. Games use named actions while tools can inspect raw events and physical state. Input maps are serialized project/user data; replay and tests can inject recorded frames at the simulation boundary.

The device provider remains replaceable. The engine owns action semantics, lifecycle rules, replay representation, and the agent-facing inspection/injection contract. See the [input subsystem research](../../research/subsystems/devices/input.md) for prior art, candidate tradeoffs, dependencies, Blood gates, and open questions.

## Tick assignment and replay

The following is the proposed assignment policy until a target-specific input
decision replaces it. Each simulation tick has a half-open interval in a versioned simulation-input time domain (not raw device wall time)
`[tick_start, tick_end)`, where `tick_end = tick_start + fixed_dt`. A normalized
event is assigned to the first tick whose interval contains its timestamp; an
event exactly at `tick_end` belongs to the next tick. Events earlier than the
current assignment cursor are late-input errors in a controlled run, not
silently reassigned. Events with the same timestamp retain their recorded
sequence number, and action mapping is evaluated in that sequence order.
Controlled tests use virtual input timestamps or assigned frames. Record
discontinuities (including dropped intervals) and the declared late/drop
policy. Never infer source timestamps from simulation counters.

Catch-up limits, time-scale changes, and dropped/slow simulation work never
reassign an already assigned event. A run records both source timestamped
events and resulting per-tick action frames, including the assignment
policy/version. Replay uses the recorded per-tick frames as authoritative and
may validate them against source events, but must not consult a live clock or
re-run device sampling to decide tick membership. This policy must be tested at
interval boundaries, with duplicate timestamps, late events, pause/step,
time-scale changes, and bounded catch-up/drop behavior. Use
[E2E-RUN-001](integration-workflow.md) for this trace and
[SVC-INPUT-001](../service-contracts.md) for the neutral transition.

## Paused input

Under the [agreed pause rule](../../decisions-made/engine-control.md#pausing-a-live-world),
queueing appends input for a named future tick only. The append and its
retry leave simulation time, tick and the input consumption cursor fixed.
The retry cannot append a duplicate. A successful Step consumes the assigned
frame once, leaves later input pending and returns paused. An observation
or transaction cursor can advance independently during a live edit.
See the [one-input check](../tooling/agent-debug.md#paused-door-check) and
[failed attempt](../runtime/step-recovery.md#fail-after-work-starts).

**Proposed device policy.** Map unpaused wall-time intervals to input time
using the recorded time-scale segments. Freeze that mapping and the
assignment cursor during pause. Route spontaneous device events to the UI
only. Resume with current held controls as a new baseline at the next
eligible tick. Never replay abandoned transient edges. A deliberate Step
uses its assigned frame without sampling editor input.

## Who owns a held press?

**Proposed.** Route each physical activation to its declared player,
context and action. Carry consumption through release across modal close,
pause and [private play](../tooling/playable-previews.md). A held baseline
cannot recreate a consumed press. When focus or a device disappears,
neutralize the old context. If the control returns held, require an
observed neutral state before rearming it. Preserve unrelated controls.
Record routing and neutral transitions for replay, including what a
gameplay poll can see.

Repeat [Use versus Wave](../presentation/ui.md#one-press-one-intended-action).
Hold confirm after Use. In separate runs pause and resume, lose focus,
reconnect the pad and switch to a trial and back. Close the modal and
sample gameplay every tick. Require zero waves and exactly one use
until release. A fresh press gives one wave. After control returns,
while the first player still holds confirm, have a second player press
and release Wave once on another pad. Require one wave for that player
and none for the first until their own release and fresh press.
At M5 inject events headlessly. Repeat with actual focus, devices and
view changes on the applicable interactive profile.

## When movement is blocked

Record each assigned frame once and distinguish [two wait policies](../runtime/streaming/partition.md#demand-over-time).
A blocked move can expire on its assigned tick. A scripted request may
stay pending under its own identity. Recheck the destination and current
authority before executing it once. Cancel a superseded request. Never
replay old frames or add missed distances to a later movement.
