# Neural physics methods beyond NeDO

This note separates methods that are often grouped under “neural physics.” They solve different problems, and none of the reported evidence establishes a drop-in neural replacement for a general game engine's rigid-body solver.

## NeRD: learned articulated-robot simulator

[Neural Robot Dynamics (NeRD)](https://arxiv.org/abs/2508.15755) is a robot-specific learned dynamics model for articulated rigid bodies with contact. It is not a generic solver for arbitrary rigid bodies, nor a learned controller. A controller supplies commands/torques; classical collision detection supplies contact points, normals, and distances; NeRD predicts the robot state change using the robot state, contact data, torques, gravity, and a ten-step history. It replaces low-level forward dynamics and contact-solver modules in a conventional simulator, while retaining collision detection and time integration. Its model is trained against trajectories from the Featherstone solver in Warp (100,000 randomized 100-step trajectories per robot). The authors integrated it as a replaceable Warp backend.

Reported evidence is promising within that scope:

- Six systems were studied (Cartpole, double pendulum, Ant, Franka, ANYmal, cube toss). For 2,048 passive trajectories, the 1,000-step Cartpole errors were 0.033 m in base position and 0.075 rad in the revolute joint; for 500-step Ant, mean base position/orientation errors were 0.057 m and 0.095 rad. Seven varied double-pendulum ground/contact setups had maximum mean joint error 0.056 rad after 100 steps.
- PPO policies trained only in NeRD transferred to the analytical simulator with reward differences from -0.07% to +17.21% across seven reported tasks. A Franka reach policy transferred zero-shot to hardware with 1.927 ± 0.699 mm steady-state error, compared with 4.647 ± 2.667 mm for the policy trained in the analytical simulator.
- For 512 parallel Ant environments, the paper reports 46K FPS for NeRD versus 28K FPS for Warp with 16 substeps. It explicitly calls the comparison non-definitive. The paper's accessible text does not identify the GPU model, so this should not be treated as a hardware-independent speed claim.

**Limits for Ichor:** results concern six known robot/articulation models and defined task distributions, not arbitrary user-created body topologies, unconstrained object piles, general joints/vehicles, broad material/contact settings, or deterministic replay guarantees. It needs a training corpus and robot-specific model, plus collision/contact inputs from a classical engine. It may be valuable as an opt-in robotics/simulation backend or for calibrated digital twins; the paper does not justify replacing default game physics. The authors themselves characterize it as robot-specific. See the [paper](https://arxiv.org/abs/2508.15755) and [project overview](https://neural-robot-dynamics.github.io/).

## Distinguish four kinds of “neural physics”

| Method type | What is learned | Example | What it means for a game engine |
|---|---|---|---|
| Learned controller / policy | Action from observation | PPO policies trained in NeRD, [learned character controllers](../locomotion/README.md) | Controls a simulator. Collision solving and physical validity remain separate concerns. |
| One-step dynamics model / surrogate | State transition, often for a fixed system or data distribution | NeRD; learned rigid-body contact models discussed in NeRD's related work | Can replace or approximate dynamics in its training domain; error may compound in long rollouts. |
| Learned iterative optimizer | Update rule for iteratively minimizing a physics objective | NeDO | Still solves the supplied objective iteratively; can potentially trade iterations for accuracy. Its current demonstrated domain is deformables, not general rigid-body contacts. |
| Neural constitutive law / learned material | Material response law inside a conventional numerical simulator | [NCLaw](https://arxiv.org/abs/2304.14369) | Learns constitutive behavior from motion while retaining the simulator's numerical integration/solver. Useful for material modeling, not a whole physics engine. |
| Classical solver accelerated on GPU | The same modeled equations/algorithm, parallelized for GPU | [Warp](https://github.com/NVIDIA/warp), [Newton](https://github.com/newton-physics/newton), GPU rigid-body/contact solvers | GPU execution is not neural. Main tradeoffs are throughput, transfer/synchronization costs, hardware support, and workload scale. |

NeRD's result should not be summarized as “neural solvers are faster.” It reports a particular amortized learned simulator on many parallel copies of one robot, compared against a particular Warp configuration. NeDO is more directly a learned numerical optimizer: it consumes objective gradients and emits iterative position updates. A GPU classical method such as Warp or Newton computes conventional equations on GPU kernels and does not acquire a learned approximation error merely by running on a GPU.

## Other relevant work and its transfer limits

- [NCLaw (ICML 2023)](https://proceedings.mlr.press/v202/ma23a.html) learns constitutive laws from motion observations, with architectural priors such as rotation equivariance and undeformed-state equilibrium. This targets data-driven material response in PDE simulation; it is not a replacement for collision detection, contact resolution, or time integration.
- [Neural Modular Physics for Elastic Simulation (preprint, 2025)](https://arxiv.org/abs/2512.15083) modularizes elastic simulation into neural components. It is relevant prior art for composing learned modules, but is still an elastic-simulation method and does not establish arbitrary game-world rigid contacts or a universal solver API. Do not confuse it with [Learning Modular Simulations for Homogeneous Systems (NeurIPS 2022)](https://proceedings.neurips.cc/paper_files/paper/2022/hash/5f1b350fc0c2affd56f465faa36be343-Abstract-Conference.html), which composes learned models for homogeneous multibody systems using graph networks and neural differential equations.
- [NeuralClothSim (NeurIPS 2024)](https://proceedings.neurips.cc/paper_files/paper/2024/hash/c7649eeb93d2fad0ced9a3b974260710-Abstract-Conference.html) is a quasistatic thin-shell cloth method that stores deformation in neural fields and supports arbitrary-resolution surface queries. This is a specialized cloth representation/simulator, not a general deformable or rigid-body contact solver.
- [Simplicits (2024)](https://arxiv.org/abs/2407.09497) fits per-object implicit networks as reduced deformation bases for mesh-free elastic simulation. This is a neural reduced-order representation, not evidence that a single learned solver generalizes across arbitrary game objects and interactions.
- [Graph Network Simulators (ICML 2020)](https://proceedings.mlr.press/v119/sanchez-gonzalez20a.html) learn particle-based dynamics from example trajectories across domains including fluids, rigid interactions, and deformables. These are rollout predictors trained on data, so extrapolation, stability, and accumulated trajectory error must be evaluated for each target domain.
- [NVIDIA Warp](https://github.com/NVIDIA/warp) is a GPU programming framework for differentiable simulation kernels, and [Newton](https://github.com/newton-physics/newton) is a GPU-accelerated physics engine with multiple solver backends. These are examples of GPU-classical/hybrid infrastructure, not evidence for a universal learned solver. Their GPU-centric stacks also need a separate portability assessment for Apple Silicon and non-NVIDIA deployment.

These are research directions and prior art, not dependency recommendations. Relevant hybrid architecture to keep open: conventional, mature rigid-body collision/constraint solving as the baseline; separately selected optional solvers for deformable or fluid domains; learned constitutive models or learned iterative updates behind explicit interfaces when validated. The solver boundary should expose state, diagnostics, determinism/replay properties, supported model classes, and backend requirements to tools and agents.

## Benchmark implications

Compare learned and classical candidates on identical workloads and hardware, separating (a) one-world interactive latency from (b) throughput across many independent worlds. Report wall-clock, steps/sec, energy/residual or constraint error, penetration/contact error, stability failures, conservation drift where applicable, repeatability across runs, and error growth over long rollouts. Include in-distribution and held-out geometries/materials/contact configurations. For learned systems, record model-training time/data, model size, inference backend, and out-of-distribution failures; for GPU systems, report device/driver and CPU fallback, transfer, and synchronization costs. A high aggregate FPS number alone does not show suitability for a general-purpose engine.

## Blood integration status

Whether Ichor can host these backends efficiently depends on Blood's FFI/ABI,
C interop, memory ownership, threading and supported target platforms.
Keep backend selection open pending [target-specific tests](../../blood.md).
