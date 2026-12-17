# Who moves one character?

**Proposed interface, unverified.** In **Character Control → Locomotion**,
inherit a prefab choice or set an instance override. Default to conventional.
A learned request names a [pinned policy profile](transfer.md) and either
requires it or explicitly allows a named conventional fallback. Characters
can differ inside one world. The world's physics backend stays fixed.

The editor and CLI would share [typed operations](../../../decisions-made/engine-control.md).
Inspect the character ID, request and source, effective controller, rig,
policy generation, capability mismatch or fallback reason, last control tick,
support contacts, drive saturation and recovery phase. Apply
[EXE-BARRIER-001](../../../architecture/runtime/execution-design.md#contract-index)
for revision, deterministic order and state-dependent world epoch,
observation sequence, tick, safe point and phase. Reject stale edits.
Show changes pending until spawn or explicit reset. Never rewrite the
prefab on fallback. Once a controller drives real bodies its state is authoritative.
Graphics presets and distance may change presentation only.

## One fixed tick

1. **Ichor** assigns the player action frame or AI intent. Pass desired
   speed, travel direction, facing and permitted actions plus a sampled
   reference pose. Start with the current pose only. A longer clip horizon
   must be pinned and identical for both controllers, derived solely from
   information already available. Read the last published pelvis and joint
   state, velocities and support contacts. Filter terrain probes at the
   pre-step boundary. Start with a known pose and empty history. Reinitialize
   on teleport or respawn. No look-ahead at future input or contacts.
2. **Controller** computes rule-based or learned corrections to the same
   reference. A replaceable inference runner evaluates frozen weights at the
   declared tick cadence. Validate shape, finiteness and range, bound target
   angles and slew, and hold targets between scheduled evaluations. Keep
   history, phase, random state and held actions per instance, even in batches.
   Stage the entire tick before committing controller state or drives.
3. **Physics backend** applies bounded joint drives at each substep. It owns
   collision detection, contacts, constraints, reaction forces, integration
   and the resulting simulated root and links. A policy cannot place the
   root, award grounding, inject a contact or bypass a joint limit.
4. **Publish once.** Gameplay reads post-step state and events. Animation
   maps the pose to the visible skeleton. Presentation IK cannot change a
   hitbox. Record the source tick and phase at each handoff under
   [PHYS-OBS-001, PHYS-EVENT-001 and PHYS-TRANSFORM-001](../../../architecture/simulation/physics.md#fixture-profile-contracts).

## Recovery and failure

In conventional travel the movement controller drives the collision body.
On knockdown retire its drive and transfer pose and velocity to the powered
ragdoll at a tick boundary. While simulated, choose a face-up/down recovery
clip, align it to the body and ramp motors. Return control only with support
and a clear swept standing volume. If blocked, stay down and retry. The
powered trials keep physics in charge through get-up. Never drive a second
colliding capsule or apply root motion twice.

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
If authorized, initialize that actor's qualified rule-based drive on the
same body from its current pose, velocity, support and phase. Latch and
record the switch. Valid rows proceed unchanged once all rows resolve.
If any required row fails, commit none and stop before stepping. A valid
stumble is a gameplay event, never an inference error.

[Qualification checks](checks.md) · [Animation and input contracts](../../../architecture/service-contracts.md)
