# What survives a change of rig or physics engine?

**Research proposal.** Separate training tools from the runtime character.
Ichor would own the intent, rig and drive descriptions, observation and
action schemas, profile selection, state and traces. Retain the option to
replace both the offline trainer and the [runtime evaluator](control.md).

**Offline.** Retarget licensed clips to one physical rig. Train against a
specified simulator with steering, starts, stops and disturbances. Reward
progress and tracking, penalize slips and extreme drives, and train getting
up separately if claimed. Record data and weight provenance, distribution
rights, reference controller, simulator and version, reward and termination
rules, seeds, randomized ranges and held-out cases. Keep trainers, source
datasets and training-only observations out of the game.

If traversal clips are scarce, [PARC](https://xbpeng.github.io/projects/PARC/index.html)
demonstrates expanding a dataset with generated moves corrected by a
physics tracker. Defer this extra training loop until missing terrain
examples explain a measured failure. Keep test layouts out of augmentation.

**Inference.** Package only permitted runtime assets. Bind the model digest,
runner build and provider, operator set, precision, observation order,
normalizers, reference source and horizon, joint frames, units,
target scaling, gains, limits, history reset, control period and physics
substeps to the tested rig and adapter profile. Pin any required reference
clips or motion database too. Check recorded input/output vectors through
the target runner before closed-loop tests. Matching outputs on a frozen
input cannot establish that the body will balance.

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
