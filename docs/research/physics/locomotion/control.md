# Who moves one character?

**Proposed interface, unverified.** In **Character Control → Locomotion**,
inherit a prefab choice or set an instance override. Choose conventional
movement (A, trial baseline), powered rules (B), learned corrections (C) or a
direct policy (D). These are proposed choices, independent of visual detail.
A learned request names a [pinned policy profile](transfer.md) and either
requires it or explicitly allows a named conventional fallback. Characters
can differ inside one world. The world's physics backend stays fixed.

The editor and CLI would share [typed operations](../../../architecture/tooling/agent-discovery.md#example-catalog-entries-for-review).
Inspect the character ID, request and source, effective controller, rig,
policy generation, capability mismatch or fallback reason, last control tick,
support contacts, drive saturation, reference source (or none) and any
recovery trigger. Label inferred phases separately from explicit decisions. Apply
[EXE-BARRIER-001](../../../architecture/runtime/execution-design.md#contract-index)
for revision, deterministic order and state-dependent world epoch,
observation sequence, tick, safe point and phase. Reject stale edits.
Show changes pending until spawn or explicit reset. Never rewrite the
prefab on fallback. Once a controller drives real bodies its state is authoritative.
Graphics presets and distance may change presentation only.

## One fixed tick

1. **Ichor** assigns the player frame or AI intent. Supply desired velocity
   (including zero), facing and permitted actions. Read published joint
   poses, body velocities, gravity direction and support contacts. Sample
   filtered terrain probes at the pre-step boundary. No future inputs or
   contacts. Reset per-instance history at spawn and teleport.
2. **Character Control** chooses targets. A commands a movement motor
   and samples animation. B and C see the same current clip target and
   adjust it using [rules](balance.md) or learned corrections. Pin any
   longer reference horizon equally. D generates all driven joint targets
   from intent, sensed state and its own history, including during a fall.
   A fixed neutral pose may define the zero of its actions. No clip clock,
   motion search, external foot plan, fall flag or get-up timer drives D.
   A learned selector counts only if it makes that decision from the same inputs.
3. **Physics backend** applies bounded joint drives at each substep. It owns
   collision detection, contacts, constraints, reaction forces, integration
   and the resulting simulated root and links. A policy cannot place the
   root, award grounding, inject a contact or bypass a joint limit.
4. **Publish once.** Gameplay reads post-step state and events. Animation
   maps the pose to the visible skeleton. Presentation IK cannot change a
   hitbox. Record the source tick and phase at each handoff under
   [PHYS-OBS-001, PHYS-EVENT-001 and PHYS-TRANSFORM-001](../../../architecture/simulation/physics.md#fixture-profile-contracts).

For C/D evaluate frozen weights at the declared cadence. Before stepping
validate shape, range and finiteness, bound angles and slew, and hold
targets between updates. Stage actions and history per actor, even in a batch.

## Recovery and failure

In conventional travel the movement controller drives the collision body.
On knockdown retire its drive and transfer pose and velocity to the powered
ragdoll at a tick boundary. A/B/C choose an authored face-up/down get-up,
align to the body and ramp motors. Wait for support and standing clearance.
A alone hands back to the movement motor. Never drive a second colliding
capsule or apply root motion twice.

D must find its own sequence, including when to stay down, brace, roll,
rise or change course. The test observes contact and clearance without
triggering the policy. Keep sending the latest intent. Physics determines
whether a step lands or the character actually goes down.

Preflight rig, model, runner and motor capabilities using
[EXE-BACKEND-001–004](../../../architecture/runtime/execution-design.md#contract-index).
Resolve a permitted substitute visibly before tick 0, otherwise reject the
profile. A substitute must pass its own preflight, including any motors it
needs. Reject an incompatible later spawn before inserting any bodies.

**Synchronous first trial.** Wait for all due rows. Match each to the
character, generation, observation and requested control tick. A slow
evaluation stalls the tick and counts as a hitch. Reject a stale result
even within one generation. A hung runner aborts the run without advancing.
Elapsed time never chooses an action.

On a missing or invalid row discard its action and proposed history.
Only an authorized, preloaded fallback qualified on that body and pose
may take over. B needs its own clips and phase initialization from pose,
velocity and support. D may have neither clips nor phase. Latch and record
the switch. Commit valid peers unchanged after all rows resolve, or advance
none if an actor lacks a permitted substitute. A fall is a gameplay outcome.

[Qualification checks](checks.md) · [Animation and input contracts](../../../architecture/service-contracts.md)
