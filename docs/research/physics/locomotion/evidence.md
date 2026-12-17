# What the examples establish

Public sources checked 17 December 2026. No package, model or timing below
was tested in Ichor. See the proposed [matched trials](fixtures.md).

## Conventional control

- Epic's [game sample](https://dev.epicgames.com/documentation/unreal-engine/game-animation-sample-project-in-unreal-engine)
  uses motion matching over recorded moves. [Control Rig](https://dev.epicgames.com/documentation/unreal-engine/control-rig-in-animation-blueprints-in-unreal-engine)
  supports ground alignment. Its [pose snapshot example](https://dev.epicgames.com/documentation/unreal-engine/animation-pose-snapshot-in-unreal-engine)
  blends a ragdoll into a triggered get-up. Automatic recovery on stairs remains a test.
- Jolt's [CharacterVirtual](https://github.com/jrouwe/JoltPhysics/blob/e1e237ba59550369145b8f05b0e81a909d8d9e2c/Docs/Architecture.md#L707-L729)
  handles slopes and steps via queries. It needs explicit peer handling and
  is invisible to ordinary rigid bodies without an inner body. `Character`
  is a rigid body. The [motor sample](https://github.com/jrouwe/JoltPhysics/blob/e1e237ba59550369145b8f05b0e81a909d8d9e2c/Docs/Samples.md#L52-L64)
  drives a ragdoll toward a sprint pose. For a stronger physical comparator
  borrow the stance, torso and swing-leg feedback ideas from
  [SIMBICON](https://people.cs.ubc.ca/~van/papers/2007-siggraph-simbicon.pdf#page=3).
  Exclude its learned predictive torque component from the rule-based arm.

## Product and research evidence

| Source | Demonstrated or reported | Limit for Ichor |
| --- | --- | --- |
| [DeepWoc 1.0, Unity Asset Store](https://assetstore.unity.com/packages/tools/physics/deepwoc-deep-learning-based-character-controller-445502) | AiKodex advertises movement, jump and aim inputs, 50 Hz control, 200 Hz articulated physics and four CPU ONNX models for locomotion, sprint, get-up and pose following. It lists rough ground, stairs and front/back get-ups. | Vendor claims. The mannequin has 21 rigid parts. The publisher warns of falls, high simulation cost, untrained sprint strafing and experimental proportions outside 85–115%. Training recipe, joint-level schema, Apple timing and weight portability remain unknown. |
| [DeepMimic §5](https://arxiv.org/pdf/1804.02717#page=4) | Reinforcement learning combines motion imitation with task rewards. Local link state, velocities, phase and optional goal feed a 30 Hz policy that supplies joint orientation targets to proportional-derivative (PD) drives. | The [composite demonstration](https://arxiv.org/pdf/1804.02717#page=11) combines separate face-up and face-down get-up skills with other policies. Tracking alone cannot establish recovery. The authors [deprecated the original Bullet code](https://github.com/xbpeng/DeepMimic/blob/1f915c52fcd4b95b5f5f15b759ae91bd81e9a801/README.md). |
| [MimicKit](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/README.md) | Research framework. Its [spin-kick example](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/data/envs/deepmimic_humanoid_env.yaml) uses future reference steps and early termination. A [steering task](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/mimickit/envs/task_steering_env.py) scores travel and facing separately. | A task, simulator configuration and checkpoint must be evaluated together. Ending a failed training episode can hide an inability to recover in continuous play. |

## Alternatives worth isolating

- **Balance.** [Ubisoft's DReCon](https://static-wordpress.akamaized.net/montreal.ubisoft.com/wp-content/uploads/2019/11/13214229/DReCon.pdf#page=2)
  learns corrections to motion-matched joint targets. The authors use
  60 Hz physics and 30 Hz control (Table 2). [Table 4 and §8](https://static-wordpress.akamaized.net/montreal.ubisoft.com/wp-content/uploads/2019/11/13214229/DReCon.pdf#page=10)
  report 40 µs kinematic control, 40 µs state construction, 60 µs policy
  evaluation and 200 µs physics, 340 µs total on one Xeon E5-1650 v3
  thread. Natural get-up remained open. Reprice every stage on the target.
- **Recovery.** [PHC](https://arxiv.org/abs/2305.06456) tracks reference motion
  and learns recovery after falls. Its [repository](https://github.com/ZhengyiLuo/PHC/blob/846988d433ce1f341e85ac6fbd2cd51911bb3341/README.MD)
  explicitly distinguishes a single-primitive training variant without recovery.
  Test prone and supine starts independently of tracking scores.
- **Broader control.** [MaskedMimic](https://research.nvidia.com/labs/par/projects/maskedmimic/)
  demonstrates steering, paths and partial pose goals on simulated characters.
  The [ProtoMotions inference example](https://github.com/NVlabs/ProtoMotions/blob/ad3be4df7d0841c30d2cb1e26d2a60262ce43b6d/examples/inference/masked_mimic.py)
  expects compatible training for its get-up goals. Price that flexibility
  only if games need multiple goal types. None of these studies qualifies
  Ichor latency, replay or redistribution rights.
