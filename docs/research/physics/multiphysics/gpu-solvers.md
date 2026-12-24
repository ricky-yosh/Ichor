# GPU multiphysics and batched simulators

**Research note · 2026-12-08 · No dependency selected**

## Decision relevance

GPU simulation is a workload strategy as much as a solver choice. It can make large batches of similar worlds extremely fast, and it enables particle/deformable methods that are awkward to run at scale on CPU. That does not establish it as the right default for an interactive game, where one heterogeneous world must meet a frame deadline on machines without NVIDIA GPUs. Keep the question open: use a CPU-first general rigid-body runtime with optional accelerator solvers, or make a GPU execution model foundational and provide a fallback?

## What the evidence supports

| System | Demonstrated strengths | Limits relevant to Ichor |
| --- | --- | --- |
| **Newton + Warp** | A modular simulation framework with multiple solver families (including MuJoCo, XPBD, VBD, MPM and others); supports rigid/soft/deformable simulation and custom solver coupling. NVIDIA's launch article shows MPM sand coupled to rigid-body dynamics. Newton's current VBD guide documents cloth, tetrahedral soft bodies, rigid bodies, self-contact and rigid-soft/body contact. | Newton is explicitly aimed at robotics/research workflows, with a Python API and OpenUSD-centered model path. Warp's current supported GPU path is CUDA; macOS and Apple Silicon run CPU only, without Metal acceleration. Coupled solvers remain experimental and have concrete unsupported options and contact limitations. |
| **MuJoCo Warp (MJWarp)** | A GPU implementation of MuJoCo aimed at NVIDIA hardware; examples include articulated robots, rigid contacts, cloth/flex, SDFs, and batched rendering. The project publishes nightly benchmark results. | CPU is supported for development/debugging, but fast execution requires NVIDIA GPU. Its published fit is high-throughput robotics research. Current README lists unsupported PGS, some plugin types, experimental Flex parity, and no Warp autodiff. Feature compatibility and rendering path require auditing against a game-engine scene model. |
| **MJX-JAX** | JAX reimplementation runs on NVIDIA and AMD GPUs, Apple Silicon, and TPUs. It maps naturally to vectorized batches and differentiable learning workflows. | Its own docs say a single scene can be 10× slower than CPU MuJoCo; it is optimized for thousands/tens of thousands of parallel identical scenes. Docs describe weaker broad phase, mesh collision performance/memory costs, and more rapidly declining throughput as contact-heavy humanoids increase. MJX-Warp addresses several of these bottlenecks but narrows acceleration to NVIDIA. |
| **NeRD / FlashNeRD** | Learned articulated-body dynamics can greatly accelerate a fixed robot workload; a two-way mode predicts free-motion accelerations while MuJoCo Warp handles contact. | This is a learned model, not general-purpose physics. The preview is tied to morphology, actuator/drive properties and timestep, and reliable predictions require training-distribution coverage. Reported fast step rates do not imply equivalent contact fidelity or arbitrary scene support. |

## Quantitative claims and how to read them

- NVIDIA's Newton announcement reported **>70× for humanoids and 100× for in-hand manipulation** for MuJoCo Warp. This is an announcement claim without a full apples-to-apples comparison in that article; do not use it as a game-frame benchmark.
- MuJoCo's MJX docs report a specific **single humanoid** benchmark at **650K steps/s** on an Apple M3 Max CPU, **1.8M** on a 64-core AMD 3995WX CPU, **950K** on an A100 with MJX-JAX batch size **8192**, and **2.7M** on an 8-chip v5 TPU with batch size **16384**. Because hardware and batch sizes differ substantially, these are context, not direct solver rankings. The docs explicitly observe MJX-JAX throughput falls faster as humanoids/contact candidates increase.
- MJX-Warp docs show, for a different batched-rendering/graph workload, **3.35M SPS** for pure Warp vs **2.96M** through JAX FFI, falling to **0.80M** when forcing graph recapture every step (Humanoid). This makes integration/synchronization overhead a first-order variable.
- Newton's `newton-neural` preview reports for a single-GPU ANYmal C PPO task: FlashNeRD simulation stepping **~30× in FP16** and **7–10× in FP32** versus MuJoCo Warp, but only **2–3× end-to-end RL training**; transfer back to MuJoCo Warp had a somewhat higher fall rate. This is a task- and training-data-specific result, not a general rigid-body solver comparison.

All throughput claims should be re-run against identical scenes, accuracy/stability tolerances, contact counts, timestep, warm-up, compilation, reset/observation/render costs, and hardware. Report both steady-state step time and full-frame budget, plus cold-start cost and p50/p99 latency. Avoid comparing many-world aggregate steps/s with one-world frame latency.

## Portability and integration implications

- Warp supports CPU execution across supported platforms; its own current compatibility FAQ says macOS uses CPU and offers no Metal acceleration. Newton's install guide likewise labels macOS CPU-only. Thus Newton/Warp is not a cross-vendor GPU backend for an Apple-Silicon-first engine.
- MJX-JAX is the broadest accelerator route in this set (including Apple Silicon and AMD GPUs), but its batch specialization, JAX/XLA runtime, and single-scene tradeoff make it a poor assumption for the default real-time loop without profiling.
- Newton is Apache-2.0; MuJoCo Warp is Apache-2.0. Warp's repository uses Apache-2.0. Licensing appears permissive, but transitive runtime/CUDA redistribution and any chosen backend's dependencies still need a separate audit.
- These projects expose Python-first interfaces and GPU-resident data flows. The [local Blood probes](../../../../PROGRESS/blood-runs.md#local-observations) leave each solver ABI, device memory ownership and host-call cost unqualified. Compare a thin native boundary with a separate process before promising in-process integration.

## Provisional architecture implication

Treat accelerators as **optional solver backends behind an engine-owned physics contract**, not as the engine's sole world-state authority. Preserve an interoperable CPU path for interactive single-world play, replay/debugging, and non-NVIDIA platforms. Evaluate GPU batch simulation for editor previews, automated playtesting, deterministic workload farms, and optional high-particle scenes. Consider a conventional rigid-body solver plus a specialized deformable/fluid solver only through a measured coupling seam: Newton demonstrates that coupling is possible, while its public coupling docs currently call the framework experimental and document restrictions (including limited joint rows, tuning-sensitive stability, and only VBD consuming full-surface rigid-soft contacts).

This is a research recommendation, not an approved architecture or dependency choice. The engine-level state model and Blood interop must be designed first.

## Primary sources

- [Newton overview](https://newton-physics.github.io/newton/stable/guide/overview.html), [installation and platform requirements](https://newton-physics.github.io/newton/stable/guide/installation.html), [solver comparison](https://newton-physics.github.io/newton/stable/solvers/index.html), [VBD capabilities](https://newton-physics.github.io/newton/stable/solvers/vbd.html), and [coupled-solver limitations](https://newton-physics.github.io/newton/1.8.0/concepts/coupling.html).
- NVIDIA, [Newton announcement and MPM/rigid coupling example](https://developer.nvidia.com/blog/announcing-newton-an-open-source-physics-engine-for-robotics-simulation/).
- [MuJoCo MJX docs: implementations, portability, performance and sharp bits](https://mujoco.readthedocs.io/en/stable/mjx.html); [MJWarp repository: capabilities, limitations, nightly benchmarks and license](https://github.com/google-deepmind/mujoco_warp).
- [NVIDIA Warp compatibility FAQ](https://github.com/NVIDIA/warp/blob/main/docs/user_guide/faq.rst) and [repository installation notes](https://github.com/NVIDIA/warp).
- [Newton Neural / FlashNeRD evidence and scope limits](https://github.com/newton-physics/newton-neural).
