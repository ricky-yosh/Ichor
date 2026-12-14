# Advance once and publish a pose

[Hair motion](README.md) · [Animation](../../presentation/animation.md) · [Physics snapshots](../physics.md#fixture-profile-contracts)

**Proposed, unverified.** Give each instance one simulation clock. The
game's fixed tick supplies poses. A cosmetic group can run at a lower
cadence with bounded substeps. Visual frame rate, multiple viewports and
inspection never advance it again.

## One step

1. After final pose authority resolves, snapshot previous and current
   root frames, rig, body and clothing proxies, object transforms, wind
   field and discontinuity flags at named times. Sample moving inputs at
   each substep. Keep the solver near a local origin. Carry world inertia
   through changes of frame exactly once.
2. Predict motion from velocity, gravity and drag relative to local air
   velocity. Interpolate a seeded gust across space and time. Scale drag
   by exposed length and direction. Pin root position and control the
   tangent over the first span. Apply authored ties in moving frames.
3. Solve length, rest bend, shape retention and [contacts](contacts.md)
   together. For oriented rods evolve material rotation and angular
   velocity, resist relative twist and shear, and retain intrinsic curl.
   Check residuals after the last correction. Recompute velocities from
   accepted motion. Reject nonfinite output and report the failing group.
4. Publish tick pair, interpolation factor, pose and asset generations,
   guide positions and frames, bounds, detail map and reset reason. Attach
   previous samples for motion history. Lease buffers through the render
   fence. Derive followers in transported local frames, preserving their
   individual rest offsets. Validate the final visible shape.

Ichor retains the last valid sample and owns transfer by stable key, arc
length, time and coordinate frame. Transfer position, velocity, orientation
and angular velocity where represented. Keep multipliers, contact caches,
accelerator buffers and learned optimizer history private to their provider. A
provider unable to initialize from this sample must advertise a reset.
Exact checkpoints need a compatible, versioned record of private state.

## Which state must be reproducible?

**Cosmetic default.** One-way pose input. Save the chosen groom, persistent
style edits, binding and compatible asset identities. Reconstruct motion
on load. Varying preview cadence, detail, camera, solver or visibility
may change secondary motion. Gameplay state, queries, events, saved choices
and animation timing must agree. Reproducing the precise look needs a
pinned visual run or recorded poses.

**Gameplay opt-in.** If grabbing a braid moves a character, drive a declared
fixed-tick interaction proxy independent of the visible guides. Assign
one authority and one contact owner. Save grip, proxy pose, velocities and
pending effects. If actual strand feedback is required, qualify
[two-way coupling](../../../research/physics/multiphysics/coupling.md)
separately. Pin solver, order, numeric policy, inputs and all required
history for exact continuation. Reject incompatible snapshots before
stepping. No cross-device replay guarantee follows.

[Next · Test contact](contacts.md) · [Recover and change detail](continuity.md) · [Check replay](../../../research/physics/hair/replay.md)
