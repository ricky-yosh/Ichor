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
Paused runs do not consume the assignment cursor; an explicit queue-input operation may append events for a named future tick. The proposed interactive policy maps unpaused wall-time intervals to input time with the recorded time-scale segments; pause freezes that mapping. Spontaneous device input during pause belongs to UI only; on resume sample current held controls as a new baseline at the next eligible tick, with no replay of abandoned transient edges. Explicit step uses its named frame. Controlled tests use virtual input timestamps or assigned frames. Record discontinuities (including dropped intervals) and the declared late/drop policy; do not infer source timestamps from simulation counters.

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
