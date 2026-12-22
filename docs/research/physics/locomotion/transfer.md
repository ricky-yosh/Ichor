# What survives a change of rig or physics engine?

**Research proposal.** Separate training tools from the runtime character.
Ichor would own the intent, rig and drive descriptions, observation and
action schemas, profile selection, state and traces. Retain the option to
replace both the offline trainer and the [runtime evaluator](control.md).

## Which motions play at runtime?

| [Arm](fixtures.md) | Offline | During play |
| --- | --- | --- |
| A / B | Author or retarget clips, tune IK or drives, contact rules and get-ups. | Sample authored motion and recovery clips. A drives the travel motor. B drives the articulated rig. |
| C | Train corrections around B's motion generator under perturbations. | Search or sample the same motion library, evaluate the policy and correct joint targets. Retain recovery clips. |
| D | Train on intent changes, hard stops, idle, pushes, falls and rising from varied poses. Use retargeted motion as examples of style and recovery. | The policy produces the walk and recovery. Ship its weights, normalization and rig profile. No pose sequence, discriminator, teacher or externally timed recovery prompt is needed in the proposed direct trial. |

For D include zero-speed holds, reversals, blocked headroom and changed
commands while down. Reward timely braking and task resumption. Penalize
sliding, excessive drives and hard impacts. Keep fallen episodes alive.
Training-only posture labels can select rewards. Withhold those labels at
inference. This extends the [published evidence](sources.md).

Record rights for examples and weights, simulator version, reward and
termination rules, seeds, randomized ranges and held-out cases. Keep
trainers, datasets and privileged state out of the package.

If traversal clips are scarce, [PARC](https://xbpeng.github.io/projects/PARC/index.html)
demonstrates expanding a dataset with generated moves corrected by a
physics tracker. Defer this extra training loop until missing terrain
examples explain a measured failure. Keep test layouts out of augmentation.

## When to retrain

Bind the model digest, runner build and provider, operator set,
precision, observation order,
normalizers, reference source and horizon (none for D), joint frames, units,
target scaling, gains, limits, history reset, control period and physics
substeps to the tested rig and adapter profile. Pin any required reference
clips or motion database too. Check recorded input/output vectors through
the target runner before closed-loop tests. Matching outputs on a frozen
input cannot establish that the body will balance.

A/B need retargeting and tuning. For C, changing the clip library or
reference generator also changes the errors the policy was trained to
correct. For D, qualify stopping, falling and rising along with walking
after every dynamics change. Try the frozen weights first on supported
variants. Recalibration, fine-tuning and retraining are distinct results.

| Change | Reuse first | What could invalidate the policy? |
| --- | --- | --- |
| Different visible mesh, same physical rig | Retarget the published pose to mapped bones. | Check bind offsets, feet and visual clearance. No new physics inputs if this is strictly a skin change. |
| Similar proportions or different load | Map joint names, axes, handedness, units and limits. Test the trained range and its edges. | Mass, inertia, reach and collider changes alter support. Refit gains or fine-tune and requalify if trials regress. Reject outside the qualified envelope. |
| New topology or actions | Reuse intent, motion references where meaningful and trial definitions. | Extra limbs, missing joints or torque outputs in place of angle targets can change the observation and action spaces. Expect a new mapping and retraining. |
| New backend, rate or numeric mode | Rebuild a fresh world. Compare joint response to a step target, torque saturation, probe normals, friction and contact timing first. | PD implementations, solver iterations and delay change feedback. Recalibrate and rerun closed-loop trials. Retrain against the new dynamics if needed. No live state migration implied. |

For example, MimicKit's [Isaac Gym](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/data/engines/isaac_gym_engine.yaml)
and [Newton](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/data/engines/newton_engine.yaml)
configs both request 30 Hz position control but simulate at 120 and 240 Hz
respectively. Checkpoint portability remains unproven.

[Compare in a fresh world](fixtures.md) · [Backend decision](../../../decisions-made/physics-backends.md)
