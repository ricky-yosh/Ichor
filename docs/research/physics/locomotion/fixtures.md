# Can a character take a shove and keep moving?

**Proposed trials, unrun.** Extend the [step and platform fixture](../evaluation/fixtures.md).
Use one 1.8 m, 75 kg humanoid, identical mesh, clips, root start, surface
materials, collision scene, camera and recorded action frames.

| Arm | Controller | What can the comparison tell us? |
| --- | --- | --- |
| A · conventional game | Tuned capsule movement, authored start/turn/stop blends, stride and pelvis adjustment, foot probes and planted-foot IK. Knockdown uses [powered recovery](control.md#recovery-and-failure). | Price of the whole feature over normal play. Freeze knockdown thresholds and peer collision rules. A capsule cannot demonstrate full-body balance. |
| B · conventional physical | Powered rig following the same clips. Use support, centre-of-mass error and velocity to adjust torso lean and swing-foot placement through joint targets. | How far do tuned balance rules get? |
| C · learned physical | Replace B's balance corrections with a frozen policy. Keep B's reference generator, action limits and get-up. | Only B against C isolates learning. Later change just get-up in a separate trial. |

**Give B a fair chance.** Use the clip's stance phase and confirmed support.
During swing, shift the next foot target by bounded gains on horizontal
centre-of-mass displacement from the support foot and velocity error.
Project onto a reachable, walkable patch with the shared probes. Adjust
torso lean, clear the toe and change support on touchdown. Both B and C
use the same airborne targets and enter recovery on confirmed knockdown.

Allow each working arm two developer-days of tuning on shared development
scenes. Save the sweep, chosen parameters, selection metric, data and
separate training compute. Freeze before revealing the held-out cases.
Flag an untuned or broken baseline as incomplete.

For B/C lock body shapes, inertia, self-collision, friction, gains, torque,
sensor access and delay, solver, iterations and substeps. No root assist.
Start with 60 Hz gameplay, 30 Hz corrections and 120 Hz physics for both.
Record target holds. Any other rate needs a matched rerun and compatible
training. Charge extra world steps to the whole scene. A uses its native
movement path at the same gameplay rate.

## Paired scripts

Use fresh starts, ten seconds each. Save traces and pin the script,
terrain and input IDs and hashes in each manifest.
Cross five hidden bump layouts with two sides, two impulses (75 or
112.5 N·s) and five offsets from tick 180 (−12, −6, 0, 6, 12). Pair each
of the 100 scripts with a no-shove control. Log actual stance at impact.
Repeat start/stop tests at both control tick parities across the same five
gait offsets.

**Match the shove.** Replay each script's world-space impulse vector at
the same pelvis-local point and tick in B and C. Give A's motor the same
initial centre-of-mass velocity change at that tick (impulse / 75 kg,
1 or 1.5 m/s toward the scripted side). Verify before contact resolution.
Report angular response and A's scripted knockdowns separately. Compare
physical falls only between B and C.

| Case | Stimulus | Observe |
| --- | --- | --- |
| Uneven slope | Walk uphill at 1.5 m/s on a 12° grade with ±4 cm undulations. Shove before physics at tick 180 in the centre case. | Forward progress, lateral displacement, corrective steps, falls and time back on course. |
| Down already | Start face up, then face down on the same ragdoll in all arms. Request 1.5 m/s forward. Repeat under an obstruction that clears at tick 180. | No clipping upright, snap or extra root impulse. Measure time from clearance to stable walking, retries and secondary falls. |
| Stop and restart | On flat ground command 1.5 m/s at tick 60, stop at 180, restart at 240 facing a 90° turn. | Ticks to first response and 90% speed, stopping distance, heading error, planted-foot slide. |
| Stairs | Ascend and descend eight 0.18 m risers with 0.30 m treads. Repeat the common 0.2 m step and 1 m/s platform. | Completion, grounding errors, missed or floating steps, toe catches and drift. |
| Multiple characters | Run 1, 8 and 32 in separate lanes, then cross paths. Test uniform arms and a fixed mixed roster. Shove one actor. | CPU scaling, deadlock, peer penetration, actual contact partners and unintended changes to isolated actors. |

[Scoring, replay and Apple Silicon costs](checks.md) · [Evidence](evidence.md)
