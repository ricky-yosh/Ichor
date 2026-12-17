# Motion data in training and at runtime

[Behavior comparison](evidence.md) · [Ichor training proposal](transfer.md)

## What a demo can hide

- **[DeepWoc](https://assetstore.unity.com/packages/tools/physics/deepwoc-deep-learning-based-character-controller-445502).**
  AiKodex describes four CPU ONNX models for locomotion, sprint, get-up
  and pose following, with 50 Hz joint control, 200 Hz simulation and no
  walk cycles or blend trees. The listing warns about stumbling, untrained
  sprint strafing and proportions outside 85–115% on a 21-part mannequin.
  Training data, mode selection, joint schema and Apple cost are unknown.
- **[DeepMimic §5](https://arxiv.org/pdf/1804.02717#page=4).** Reference
  motion supplies imitation rewards. At 30 Hz the actor takes body state,
  phase and any goal and sets proportional-derivative (PD) drive targets.
  Its [walking turns and composite get-ups](https://arxiv.org/pdf/1804.02717#page=11)
  are different experiments. The authors [retired the original code](https://github.com/xbpeng/DeepMimic/blob/1f915c52fcd4b95b5f5f15b759ae91bd81e9a801/README.md).
  [MimicKit](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/README.md)
  is a framework. Its example tracker actually consumes reference targets at steps +1, +2 and +3.
- **[AMP §6](https://xbpeng.github.io/projects/AMP/AMP_2021.pdf#page=7).**
  A discriminator learns motion style from examples. The policy can
  generate joint targets without following a clip. But the [released heading/get-up scene](https://github.com/xbpeng/DeepMimic/blob/1f915c52fcd4b95b5f5f15b759ae91bd81e9a801/args/run_amp_heading_getup_humanoid3d_locomotion_getup_args.txt)
  loads clips, [adds a get-up phase to the goal](https://github.com/xbpeng/DeepMimic/blob/1f915c52fcd4b95b5f5f15b759ae91bd81e9a801/DeepMimicCore/scenes/SceneHeadingAMPGetup.cpp#L119-L126)
  and [starts a clip-duration timer on fall contact](https://github.com/xbpeng/DeepMimic/blob/1f915c52fcd4b95b5f5f15b759ae91bd81e9a801/DeepMimicCore/scenes/SceneHeadingAMPGetup.cpp#L244-L297).
  The demonstration cannot establish unprompted recovery.
- **MimicKit AMP.** The [stock setup](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/data/envs/amp_steering_humanoid_env.yaml)
  disables phase and pose targets. [Facing follows travel](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/mimickit/envs/task_steering_env.py#L185-L203).
  This leaves independent facing and turning in place open.
  The environment still [samples motion at reset](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/mimickit/envs/deepmimic_env.py#L176-L211)
  and [fails on contact beyond the allowed feet](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/mimickit/envs/deepmimic_env.py#L723-L732).
  Include idle and get-up data and continue after falls to test the larger claim.

## Why test both learned paths?

**[ReLoco](https://arxiv.org/pdf/2611.23916#page=2)** is a 2026 robotics
preprint. Human motion is retargeted and refined offline. Posture selects
training rewards. The [deployed actor](https://lequn-f.github.io/ReLoco/index.html)
uses velocity commands, body sensors and previous actions to set offsets
from a fixed joint configuration. No running reference or recovery switch
is required. Of 47 standing kicks, [Table VII](https://arxiv.org/pdf/2611.23916#page=8)
reports 34 falls with recovery, five without a fall and eight hardware
protection events. Keep all attempts in the denominator. Combined walking
and turning was limited to ±1 rad/s. Running trials used zero yaw.

**[DReCon Fig. 3](https://static-wordpress.akamaized.net/montreal.ubisoft.com/wp-content/uploads/2019/11/13214229/DReCon.pdf#page=3)**
retains a runtime motion database. The network corrects selected targets.
At 60 Hz physics and 30 Hz control, [Table 4](https://static-wordpress.akamaized.net/montreal.ubisoft.com/wp-content/uploads/2019/11/13214229/DReCon.pdf#page=10)
reports 40 µs kinematic control, 40 µs state construction, 60 µs inference
and 200 µs physics on one Xeon E5-1650 v3 thread. Those 340 µs cannot
predict an Ichor tick. Price the whole character again.

**Other ways to specify intent.** [PHC](https://arxiv.org/abs/2305.06456)
recovers while tracking reference motion. Its [single-primitive variant](https://github.com/ZhengyiLuo/PHC/blob/846988d433ce1f341e85ac6fbd2cd51911bb3341/README.MD)
can lack recovery. [MaskedMimic](https://research.nvidia.com/labs/par/projects/maskedmimic/)
shows steering with sparse goals. [Get-up prompts](https://github.com/NVlabs/ProtoMotions/blob/ad3be4df7d0841c30d2cb1e26d2a60262ce43b6d/examples/inference/masked_mimic.py)
need compatible training. [Metatron's skill](https://research.nvidia.com/labs/par/projects/metatron/)
sets timed foot targets and requests upright recovery after a height test.
Its [standing targets](https://research.nvidia.com/labs/par/projects/metatron/assets/metatron-paper.pdf#page=13)
leave hard-stop response unmeasured here. Record these assists explicitly.

## Conventional comparators

Epic's [game sample](https://dev.epicgames.com/documentation/unreal-engine/game-animation-sample-project-in-unreal-engine)
uses motion matching, [Control Rig](https://dev.epicgames.com/documentation/unreal-engine/control-rig-in-animation-blueprints-in-unreal-engine)
supports ground alignment and the [pose snapshot example](https://dev.epicgames.com/documentation/unreal-engine/animation-pose-snapshot-in-unreal-engine)
blends a ragdoll into an authored rise. Jolt's query-based [CharacterVirtual](https://github.com/jrouwe/JoltPhysics/blob/e1e237ba59550369145b8f05b0e81a909d8d9e2c/Docs/Architecture.md#L707-L729)
needs explicit peer handling and an inner body for ordinary rigid bodies
to see it. Its [ragdoll sample](https://github.com/jrouwe/JoltPhysics/blob/e1e237ba59550369145b8f05b0e81a909d8d9e2c/Docs/Samples.md#L52-L64)
shows motor tracking. Balance and get-up remain controller work.
