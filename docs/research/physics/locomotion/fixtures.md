# Four controllers, one course

**Proposed, unrun.** Extend the [step and platform fixture](../evaluation/fixtures.md).
Use the same 1.8 m, 75 kg humanoid, skeleton, visible mesh, starting pose,
camera, materials, collision scene, commands and clock. Pin hashes of all
inputs and record the actual script. Give each method access to the same
licensed motion pool. Record which examples it learns from or plays.

| Arm | Travel and recovery | Fair comparison |
| --- | --- | --- |
| A · conventional | Tuned capsule, authored starts, stops, turns, stride/pelvis adjustment and planted-foot IK. On scripted knockdown switch to powered ragdoll and authored get-up. | Product baseline for input, visible feet, task success and cost. Freeze peer and knockdown rules. |
| B · powered rules | Track the authored gait. Use support, torso lean and [step placement](balance.md). Select airborne and get-up targets by rule. | Strong physical baseline. Freeze the best qualifying rule on development scenes. |
| C · learned corrections | Keep B's reference generator, observation horizon, available correction joints, airborne and get-up routines. Replace only its balance corrections with a trained policy. | B versus C isolates learned feedback. |
| D · fully learned | Read intent and body state. Generate all joint targets, including landing, rising and resuming movement. No animation reference or recovery cue. | Compare complete physical controllers B/C/D. Removing the reference and changing the policy together cannot isolate a single cause. |

For B/C/D match bodies, inertia, friction, self-collision, gains, torque,
probes, observation delay, solver and iterations. No root assist. Start
with 60 Hz gameplay in all arms, 30 Hz powered targets and 120 Hz physics.
Record holds. Rerun changed rates on every compatible arm, report gaps
and charge extra world steps. Preserve A's native movement path.

Allow two developer-days of tuning per working arm on shared development
scenes. Preregister common C/D limits on examples, accelerator hours and
training attempts. Record data preparation, developer time, compute,
elapsed time and cost to retrain separately from runtime rankings. Freeze
all profiles before revealing test cases. A broken baseline is incomplete.

## Paired scripts

Use fresh starts and ten-second trials unless specified. Keep the whole
fall and recovery in one continuous run. No respawn, pose reset, hidden
assist or early episode termination. Pair each shove with a no-shove run.
Freeze matched held-out variations of approach distance and stride phase
on stairs, and limb arrangement and yaw for each down start. Size these
sets for the [decision margins](scoring.md#promotion-questions) in advance.
Repeated replays of one pose add no independent evidence.

| Case | Script |
| --- | --- |
| Start, brake, turn | From idle request 1.5 m/s at tick 60. At 180 separately issue zero and hold, a 90° left/right turn or a 180° reversal at speed. Also turn at 180, stop at 210 and restart against the old direction at 240. Repeat one tick later and at varied stride phases. |
| Uneven slope | Walk uphill at 1.5 m/s on a 12° grade with ±4 cm undulations. Preserve the 100 cases from five hidden bump layouts × two sides × 75 or 112.5 N·s × offsets −12, −6, 0, 6, 12 from tick 180. Separately descend and cross the slope, braking or turning at tick 180. |
| Stairs and edges | Ascend and descend eight 0.18 m risers with 0.30 m treads. Pair an open recovery step with a blocked one. Repeat the 0.2 m step and 1 m/s platform. Log toe catches, misgrounding, slip and progress. |
| Fall and resume | At 30 ticks after a severe shove keep moving, request a 90° turn or stop. Separately start prone, supine and on one side on the same ragdoll. Request walking or standing. Repeat beneath an obstruction that clears at tick 180. Allow 15 s and check premature standing and second falls. |
| Multiple characters | Run 1, 8 and 32 in isolated lanes, then crossing paths. Use uniform arms and fixed mixed rosters. Shove one. Check peer contacts, deadlock and unaffected isolated actors. |

**Disturbances.** In B/C/D apply identical world impulse vectors once at
the same pelvis-local point and tick before physics. Give A's motor the
matching linear COM velocity change only (impulse / 75 kg). Verify before
contact resolution. A cannot match angular impulse or articulated impact.
Log stance and rotation. Keep A's scripted knockdowns separate from
physical falls. Compare all four on the shared down starts.

Repeat both sides and five timings on flat ground and a narrow landing.
Use 18.75 N·s for a small bump. For the severe challenge, repeat 150,
225 and 300 N·s with the next foothold open and blocked. Freeze all
levels and score them equally across all arms. Never select cases by
one controller's failures. Label a case “no feasible step predicted”
only if the [timing and reach checks](balance.md) reject every candidate.
Record actual falls and unexpected saves. If no falls occur, mark
post-impact recovery untested. Never disable motors to force a fall or
assume an impulse proves inevitability.
[Score avoidance, impact and recovery separately](scoring.md).
