# NeDO and tinyNeDO: evidence note

**Status:** research only; neither implementation is selected for Ichor. This note separates paper-reported evidence from project and port claims. NeDO is a deformable-body optimizer, not a general rigid-body engine.

## What NeDO does

NeDO is an iterative learned optimizer for implicit-Euler deformable simulation. Each iteration receives gradients of the incremental potential plus a short history of gradients and updates, then predicts a vertex displacement. The physical energies, contact gradients, and collision pipeline remain explicit numerical code. Divide-and-Truncate (DAT) collision handling is interleaved with those optimizer iterations; it is part of the penetration-safety story, not a property guaranteed by the neural network alone. Multi-object coupling is through joint contact/friction energies and jointly truncated displacements. [Paper](https://zhoujingyu.com/nedo.pdf) · [official code](https://github.com/zhojyu/nedo)

This makes NeDO materially different from a one-shot learned motion predictor: a user-selected iteration budget controls work and residual, and the state remains an optimization state. It also means that adding a force or material still requires a correct energy and gradient implementation; the network's gradient-only input does not remove that numerical modeling work.

## Original paper: demonstrated scope and benchmark

- **Training:** fully self-supervised through incremental potential, without teacher trajectories. 15 single-layer garment templates and 56 human motion sequences; 500,000 training iterations. The official repository reports 48 minutes 47 seconds and about 9–10 GB on one RTX 4090; the paper's appendix still says 98 minutes, so record the source revision, configuration, and timing definition before comparing these training times. Training data includes HOOD, ContourCraft, VTO/AMASS, and SMPL assets; check their separate terms before reuse. [Paper, training appendix](https://zhoujingyu.com/nedo.pdf#page=17) · [official training instructions](https://github.com/zhojyu/nedo#training)
- **Inference setup:** the paper's experiments use a single NVIDIA RTX 4090. Simulation state/gradients are FP32, network FP16; PyTorch compile and CUDA Graph reduce launch overhead. Contact detection is dynamic and DAT is run for the inertial prediction and every learned displacement. The authors' two-layer profile attributes 53.5% of step time to collision detection, 11.4% to DAT, 15.8% to network forward, and 8.5% to gradients. The neural model is not the dominant cost. [Paper, profiling and Table 4](https://zhoujingyu.com/nedo.pdf#page=17)
- **Headline cloth case:** two-layer outfit, 23.1K vertices / 45.4K triangles, 1/300 s substep, 5 iterations: reported 3.08 ms average and 4.74 ms max per simulation step, effective 64.98 FPS at a 60 Hz target, with zero measured self-, inter-layer-, and body-cloth triangle intersections. At 20 iterations: 7.04 ms average, 28.40 effective FPS, also zero intersections. These are author-reported results on that hardware/workload, not a cross-engine benchmark. [Paper, Table 1 and Table 4](https://zhoujingyu.com/nedo.pdf#page=18)
- **Beyond training distribution:** paper examples include multi-layer/stitched garments, novel stiffness values, robotic cloth manipulation, plasticity/fracture, and tetrahedral Neo-Hookean bodies. A 76.3K-vertex / 181K-tet squishy ball is reported at 28 ms average, 137.67 ms max per step and 7.14 effective FPS (15–30 iterations). This is evidence of tested transfer, not broad material universality. [Paper, generalization and Table 4](https://zhoujingyu.com/nedo.pdf#page=7)
- **Observed failure:** in the paper's breakdancing comparison, NeDO at 5 iterations became NaN at 11.63 s; at 20 iterations the sequence completed with zero measured intersections at 21.55 effective FPS. Thus “more iterations buy accuracy” is useful but does not mean every fixed budget is stable for every scene. [Paper, failure annotations and Table 1](https://zhoujingyu.com/nedo.pdf#page=9)

**Important scope boundary:** evidence is strongest for cloth and selected deformable examples. Rigid bodies/articulations are described by the repository as an ongoing experimental integration into Newton (`SolverNeDO`), not as established original-paper coverage. There is no paper evidence here for a complete rigid-body solver, broad vehicle/character systems, fluids, platform-wide determinism, rollback networking, or production game-engine integration. [Newton integration note](https://github.com/zhojyu/nedo)

## tinyNeDO: useful port, claims to validate

For hair, the [rod preset audit](../hair/learned.md) traces active contact
passes and compares actual buffer sizes with the published scene table.

WrongNebula's tinyNeDO is a very recent independent implementation/port. Its public README describes a smaller multilevel/V-cycle variant, 100% GPU WebGPU implementation, a Three.js adapter, and native Metal, CUDA, Vulkan, Unity, Godot, Unreal, and Slang targets. It advertises cloth, rods, tetrahedral soft bodies, ABD rigid objects, Planar-DAT contact, and GPU-to-GPU two-way coupling. Treat these as project claims and prototype evidence, not independent validation or parity with the original paper. [Repository and license](https://github.com/wrong-nebula/tinyNeDO)

- **Apple M1, upstream measurements.** For 1,089 vertices the [Metal benchmark](https://github.com/wrong-nebula/tinyNeDO/blob/f75915d/native/metal/metal_benchmark.json) shows one forward pass improving from 0.251 to 0.232 ms with matrix instructions while the physics step worsens from 4.97 to 5.66 ms. At 4,096 vertices the step improves from 9.03 to 7.98 ms. The [workload](https://github.com/wrong-nebula/tinyNeDO/blob/f75915d/README.md) uses two substeps of eight iterations with cloth, wind, hinges, sphere and capsule. These timings exclude a complete Ichor frame.
- **Coverage.** The [conformance suite](https://github.com/wrong-nebula/tinyNeDO/blob/f75915d/conformance/README.md) permits native Metal and CUDA variants without self-contact to skip affected trajectories. WebGPU over Metal is a distinct path. Kernel parity and repeated runs on one device cannot establish cross-device replay.
- **Other reported measurements:** README benchmark tables report CUDA T4, Vulkan Xe2/RTX 4090, GPU numerical parity against a PyTorch FP32 reference, and browser scenes. E.g. the native M1 16K-vertex workload is 33.31 ms, while CUDA T4 is 8.68 ms under the listed workload. The repo itself notes version/precision-specific parity numbers; these are not accuracy or physical validation metrics. Its page claims 59.9–60 FPS for numerous small showcase scenes, but scene sizes range from hundreds to a few thousand vertices. These figures cannot be compared directly with original NeDO's 45K-triangle cloth experiment without matching setup and quality criteria. [tinyNeDO benchmarks and scene table](https://github.com/wrong-nebula/tinyNeDO#benchmarks)
- **Coupling evidence.** The [WebGPU coupling shader](https://github.com/wrong-nebula/tinyNeDO/blob/f75915d/shaders/rigid_couple.wgsl#L77-L161) evaluates sphere and oriented-box distances per vertex and accumulates clamped reaction forces and torques. This demonstrates a two-way path. Avoiding readback does not establish momentum conservation, stack stability or general shape support.
- **Maturity / reproducibility:** repo was created Dec 7, 2026; source, tests, conformance assets and an Apache-2.0 license are present, but it has no tagged releases. An issue reports the web-only demo working on one Android 11 / Mali-G76 device only after enabling experimental GPU flags in Cromite. That is useful evidence of a possible browser path, not a supported mobile matrix. [issue #1](https://github.com/wrong-nebula/tinyNeDO/issues/1) · [repo](https://github.com/wrong-nebula/tinyNeDO)

## Experimental Newton integration

At review, [Newton-Neural PR #8](https://github.com/newton-physics/newton-neural/pull/8)
was open. Its [SolverNeDO](https://github.com/AnkaChan/newton-neural/blob/64911417bcb9b3fcd5105087c52ba47da4ac3733/newton_neural/_src/solvers/solver_nedo.py)
inherits VBD step setup, detection, truncation and finalization. Learned rigid
and particle updates replace the per-color block solve. With an external
rigid solver, that solver advances bodies. Tendons are unsupported.

[Examples](https://github.com/AnkaChan/newton-neural/tree/64911417bcb9b3fcd5105087c52ba47da4ac3733/newton_neural/examples)
include joint chains, cloth on free boxes and a gripper lifting a soft cube.
[Tests](https://github.com/AnkaChan/newton-neural/blob/64911417bcb9b3fcd5105087c52ba47da4ac3733/newton_neural/tests/test_nedo.py)
exercise self-contact and joint behavior. This is source evidence only.
Ichor has no reproduced coupling or replay results. [Warp's macOS wheels](https://github.com/NVIDIA/warp#installing)
provide CPU execution without Metal acceleration.

Next, isolate [cosmetic cloth and free two-way contact](../evaluation/stages.md#one-way-cosmetic-cape).

## What this means for Ichor

NeDO is a credible candidate to benchmark as a **specialized deformable solver module**, potentially alongside a conventional rigid-body solver. Its optimization interface and energy-gradient formulation suggest extensibility, while DAT/contact detection, energy derivatives, precision behavior, and pathological cases remain substantial engineering obligations. tinyNeDO provides useful porting and integration ideas, particularly GPU-resident state and Apple Metal, but its claims need independent reproducibility before architecture depends on them.

Do not adopt either as Ichor's general physics foundation based on current evidence. No dependency decision is made here. Before any selection, compare identical cloth and soft-body scenes at matched timestep, mesh, contact policy, iteration/time budget, hardware, and precision; report residual/objective, penetration counts/depth, energy drift, NaN/failure rate over long runs, p50/p95/max frame time, and repeatability. Add adversarial contact, stiffness/mass ratios, tearing, self-contact, rigid/deformable coupling, and an Apple Silicon run. Record build steps, exact commit/checkpoint, and raw outputs. A demo FPS number alone is insufficient.

### Blood and engine integration unknowns

Blood is unreleased, so foreign-function ABI, GPU/device interop, memory ownership, async execution, and packaging assumptions remain open. In particular, determine later whether a solver can share GPU-resident buffers with rendering and other physics modules, or whether any interface imposes CPU readback/copies. Keep physics behind an engine-level solver interface until Blood's real capabilities are available; that is an architectural seam, not a dependency choice.

## Sources

- Zhou et al., [Neural Deformable Optimizer (paper)](https://zhoujingyu.com/nedo.pdf) and [project page/demo](https://zhoujingyu.com/nedo/).
- Authors' [official source repository](https://github.com/zhojyu/nedo), especially its dated training/inference notes.
- WrongNebula's [tinyNeDO repository](https://github.com/wrong-nebula/tinyNeDO), [technical write-up](https://wrong-nebula.github.io/tinyNeDO/paper.html), and [issue tracker](https://github.com/wrong-nebula/tinyNeDO/issues). Metrics in this section are repo/author claims unless explicitly described as measured evidence from the original paper.
