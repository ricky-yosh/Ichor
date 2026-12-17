# What actually makes the character move?

Public evidence checked 17 December 2026. **Shown** means an author-reported
experiment or demonstration. **Claim** means a vendor description. **Setup**
means code or configuration only. A dash means the cited sources do not
establish the behavior. No Ichor or independent reproduction here.

| Method | What controls the body at runtime? | Walk | Turn | Stop on command | Fall | Get back up |
| --- | --- | --- | --- | --- | --- | --- |
| [DeepWoc 1.0](https://assetstore.unity.com/packages/tools/physics/deepwoc-deep-learning-based-character-controller-445502) | Whole gait driven by networks. Separate get-up model. | Claim | Direction input claimed | — | Claim | Front/back claimed |
| [DeepMimic](https://arxiv.org/pdf/1804.02717#page=11) | Whole skill from body, clip phase and optional goal | Shown | Multi-clip steering shown | — | Shown across skills | Shown with separate prone/supine skills in a composite |
| [MimicKit DeepMimic example](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/data/envs/deepmimic_humanoid_env.yaml) | Spin-kick tracker with future pose targets | — | — | — | Early termination configured | — |
| [MimicKit AMP steering](https://github.com/xbpeng/MimicKit/blob/a2c41528c2a34b638611f6c618e4a59f0e151179/data/envs/amp_steering_humanoid_env.yaml) | Whole gait from state and requested motion | Setup | Heading changes every 4–7 s in setup | Excluded by 0.5 m/s minimum | Non-foot ground impact can end episode | — |
| [AMP heading + get-up](https://xbpeng.github.io/projects/AMP/AMP_2021.pdf#page=9) | Direct joint targets. Public recovery example also supplies a timer. | Shown | Banking shown | Untested at zero, 1–5 m/s commands | Forward roll shown | Recovery and task continuation shown |
| [DReCon](https://static-wordpress.akamaized.net/montreal.ubisoft.com/wp-content/uploads/2019/11/13214229/DReCon.pdf#page=9) | Learned corrections to motion-matched joint targets | Shown | 90° turns and reversals shown | — | Impact failures end trials | Open in paper |
| [ReLoco](https://arxiv.org/pdf/2611.23916#page=8) | One policy turns velocity requests into joint targets | Robot demo | Walking yaw commands tested | Standing shown, abrupt stop unmeasured | Kick-induced falls shown | Same policy resumes motion |
| [PHC](https://arxiv.org/abs/2305.06456) | Tracks supplied poses and learns recovery | Reference tracking | Reference tracking | — | Unexpected falls shown | Recovery shown for full model |
| [MaskedMimic](https://research.nvidia.com/labs/par/projects/maskedmimic/) | Whole body from partial pose goals | Path following shown | Steering shown | — | — | Requires specific training |
| [Metatron](https://research.nvidia.com/labs/par/projects/metatron/) | Whole-body policy given programmed foot goals and recovery prompts | Shown | Steering shown | Standing targets configured, braking open | Simulated collision shown | Skill signals recovery, robot and simulation demos |
| [Safe-Stop](https://arxiv.org/pdf/2609.02358#page=6) | Emergency braking specialist over an existing locomotion network | Upstream | Upstream | Robot trials | Separate damping routine | — |
| [Learning to Get Up](https://tianxintao.github.io/get_up_control/) | Dedicated learned recovery, trained without motion capture | — | — | — | Starts down | Multiple strategies shown |

A heading change need not include a stop. A steady standing pose says little
about braking distance. A recorded fall shows loss of support, without
necessarily demonstrating a protective landing. The [trials](fixtures.md)
test these separately.

[What inputs do these examples really require?](sources.md) ·
[First two experiments and player versus NPC choice](README.md)
