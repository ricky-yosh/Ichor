# What still blocks a quality recommendation?

[Controls](quality.md) · [Profile evidence](../../../PROGRESS/evidence.md) · [Matrix](../../../PROGRESS/matrix.md)

**P0 blocks a tier recommendation. P1 blocks recommending the
affected option.** These are proposed tests and decisions. The questions
below concern what the [visual checks](../../architecture/tooling/verification-design.md)
and gameplay traces can establish together.

## Shared envelope

**P0 · Decision.** [P1.4a](../../architecture/decision-queue.md) still
needs the device floor, workload, mandatory cues, allowed degradation
and frame, latency and memory limits. Include the [combined switch](quality.md#combined-stress-test)
under `GAP-PERF-WORKLOAD` and `GAP-PERF-BUDGET`. Measure peak overlap.
Keep a separate proposed 16.67 ms maximum for 60 Hz collapse frames.
The [25 ms general trial](costs.md) cannot qualify those impacts.

## Lighting

**P1 · Missing limits.** The [door and moving reflector](../subsystems/presentation/lighting.md)
already isolate spill, shadow stability and offscreen misses. For
`GAP-RENDER-2D` and `GAP-RENDER-3D` freeze lit, sealed and newly revealed
masks plus allowed leak, edge travel and update delay. Switch while the
actor exits view. Use [history checks](../atmosphere/scoring.md) and a
current probe reference. Reject a stale silhouette or light behind the
closed blocker. Keep unsupported dynamic occlusion explicit.

## Particles

**P0 · Cue policy.** [Event identity](../../architecture/simulation/integration-workflow.md#missing-end-to-end-checks)
can stay correct while a necessary warning disappears. Keep the count,
overdraw and plane-contact comparisons, including offscreen and
effects-off controls. Decide what must survive and what drops first.

Fill the pool, add one required warning, switch CPU/GPU execution
mid-burst and seek. Check one visible cue per eligible frame for its
declared interval, named drops, no duplicate burst, stable 2D order
and identical hits to headless replay. The [matrix](../../../PROGRESS/matrix.md)
has no dedicated particle acceptance row.

## Destruction

**P1 · Missing visual check.** [Physics queries](../../architecture/simulation/physics.md)
alone cannot detect a misleading proxy. Keep damage, support and
first-contact outcomes fixed. Block a route with two overlapping pieces,
either sufficient to close it. A side gap admits only the smaller actor.
Switch [rubble detail](../../architecture/presentation/geometry/lod.md)
while clearing one piece, then reload and clear the other. Compare
visible blockage and gap masks against independent sweeps for both
sizes. Reject a false opening, invisible blocker, changed clearance
or duplicate break cue. Capture the impact spike and deferred rebuild.

[Next · Sequence evidence](../../../PROGRESS/surfaces.md)
