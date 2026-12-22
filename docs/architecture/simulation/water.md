# Water at the simulation tick

[Simulation](README.md) · [Surface](../presentation/surfaces/water.md) · [Shore test](../../research/surfaces/shoreline.md)

**Proposed.** A game declares which waters affect play and which are
scenery. Author a stable body ID, footprint with holes, bottom, level
or height field, density, flow in world units per second, priority,
and any tide or wave function required by game rules. Pin units,
sampling, edge ties and clock. Reject inverted bounds and unresolved
joins. For overlaps choose highest priority then lowest stable ID per
sample. Never apply both volumes to the same displaced portion.

## Before a step

Include required bodies and neighbour samples in the [playable set](../runtime/streaming/activation.md)
for the swept step. Block on missing data. A proxy grants no wet or dry
answer. At the barrier apply scheduled edits, sample the CPU field and
record the revision and tick used for forces and controller decisions.
Expose these staged samples to tick consumers and [publish on success](../runtime/step-recovery.md#one-tick-one-outcome).

- Query membership, signed immersion, normal, velocity and body ID at
  named probes. The game sets wading, swim entry and exit thresholds,
  hysteresis and breath rules. Sweep fast crossings. A camera entering
  water changes none of these.
- For buoyancy, start with displaced volume times density times opposing
  gravity at the centre of displacement. Apply torque and drag relative
  to the current through the [physics owner](physics.md) once per step.
  Test hull sampling error separately. Native side views can use submerged
  area and declared thickness. Top-down games can use depth tiles and flow.
- Record input edits, phase, field revision, remembered transitions and
  required body state for [restore and replay](integration-workflow.md).
  Resolve perception using [observer rules](weather.md) before extraction.
  Publish consecutive samples for drawing. No screen depth, GPU readback
  or optional wake can change a decision.

Water that must conserve displaced mass or push back on a dam needs a
separate [coupling trial](../../research/physics/multiphysics/coupling.md).
A height query alone cannot establish that capability.

[Next · Render the boundary](../presentation/surfaces/water.md)
