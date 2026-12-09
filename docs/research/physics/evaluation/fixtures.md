# Benchmark scene fixtures

Each manifest has a stable ID/version and fully specifies dimensions, shape data, density/mass/inertia, initial transforms/velocities, gravity, material/friction/restitution, joints, filters, event/query expectations, mutation schedule, seed, tick count, and quality limits. Units and coordinate conventions are explicit. Backend adapters may translate representation but may not alter the intended scene. Canonical state dumps include stable object keys, quantization policy, transforms, velocities, sleep state, and sorted events; preserve unquantized values in raw artifacts.

| ID | Exact common workload | Main measurements |
| --- | --- | --- |
| `2d-drop-stack-v1` | 2D, 100 dynamic boxes (1 m square, density 1), arranged 10×10 with 0.01 m gaps above a static floor at y=0; gravity as above; 60 s simulated. | Settling, contact stability, penetration, sleep/wake, tick latency, memory. |
| `2d-joints-v1` | 2D, 100 bodies (0.25 m circles, mass 1) in a 10×10 grid of distance joints, rest length 1 m, stiffness/damping exposed in manifest; anchor one corner, impulse opposite corner at tick 60. | Constraint drift, breakage, energy, event behavior, tail latency. |
| `3d-drop-stack-v1` | 3D, 100 dynamic boxes (1 m edges, density 1) arranged 5×5×4 with 0.01 m gaps above a static 20×1×20 m floor; gravity as above; 60 s. | Settling, contact stability, penetration, sleep/wake, tick latency, memory. |
| `3d-mixed-rigid-v1` | 1000 bodies: 700 sleeping boxes (1 m), 200 dynamic spheres (radius 0.25 m), 100 kinematic boxes (0.5 m) following a manifest trajectory; 10 fixed static boxes; run 30 s. | Broadphase, waking, mixed body transitions, allocations and latency distribution. |
| `3d-joint-chain-v1` | 64 dynamic capsules (length 1 m, radius 0.1 m, mass 1) in a hinge chain; first anchored, prescribed angular impulse at tick 60, gravity on; run 30 s. | Joint drift, stability, angular limits, tail latency. |
| `queries-churn-v1` | 10,000 static boxes in a fixed seeded grid, 1,000 dynamic spheres; each tick issue the same 100 rays, 100 overlaps, and 100 shape casts; every 60 ticks destroy/create the same 100 dynamic bodies. | Query correctness/throughput, mutation cost, broadphase churn, allocations. |
| `ccd-v1` | One 0.1 m radius dynamic sphere at 100 m/s toward a 0.1 m static wall, repeated at 10, 100, and 1,000 m/s; 2,000 trials each, with the same initial offset sequence. | Tunneling/miss rate, penetration, impact response, per-step cost. |
| `cloth-contact-v1` | 3D cloth grid 64×64, 0.02 m spacing, total mass 1 kg; fixed top edge; falls 2 m onto a 2×0.1×2 m static platform; self-collision on; 10 s. | Residual/constraint error, self-intersections, platform penetration, CPU/GPU cost and memory. |
| `deformable-coupling-v1` | Same cloth as above drapes over a 1 m dynamic sphere (mass 10) initially at rest on the platform; cloth-sphere and cloth-self contact enabled; run 10 s. | Two-way momentum transfer, penetration/intersection, convergence, synchronization/transfer cost. |

**Fixture construction.** Centre the floor top at y=0. Stack centres sit at y=0.505 + 1.01 × layer metres and 1.01 m horizontal spacing, centred around the origin. The 3D stack uses a 5×5 footprint and four vertical layers. The joint grid connects horizontal and vertical neighbours once each. Freeze exact shape vertices, joint frames, kinematic paths, time-stamped inputs, contact material rules, and acceptance thresholds in a shared fixture before any candidate run. A missing feature gets an unsupported result.

**Additional specialist fixtures.** These are design specifications for future fixtures.

| Fixture | Shared scene and success measure |
| --- | --- |
| Character and vehicle | Move a capsule of radius 0.3 m and total height 1.8 m across a 0.2 m step, then onto a 1 m/s platform. Measure endpoint error and grounding ticks. For vehicles, compare four-ray suspension models on one 1,000 kg chassis with identical hardpoints, spring rates, drive torque, and bump geometry. Measure wheel travel, pitch, and missed contacts. Run articulated-wheel vehicles separately. |
| Free two-way contact | Disable gravity and supports. Fire a 1 kg sphere at 2 m/s into a free 1 kg deformable sheet. Record total linear momentum against the initial 2 kg·m/s, reaction lag in ticks, maximum penetration, and sheet strain. Sweep substeps and coupling exchange frequency. |
| Fluid and solid | Release a 1 m³ water column into a 3 m × 1 m tank behind a removable gate. Use identical boundaries, density, gravity, and gate tick. Compare front position, mass loss, peak wall impulse, and cost against a refined reference. Repeat with a free floating block and measure displacement and force. Match effective resolution and disclose boundary and viscosity models. |
| Neural solver | Run the same pinned mesh, collider trajectory, material energy, and contact tolerance through a classical and a learned method. Include unseen stiffness, fast motion, and checkpoint restart. Publish model hash, precision, residual versus wall time, intersection count, and first nonfinite tick. |

The listed scalar sizes are intentionally ordinary starting fixtures, not a universal stress limit. Add scale variants by multiplying body/mesh count by 10 and 100 while preserving layout and density. Publish exact generated coordinates/vertex/index arrays so seeded generation differences cannot affect comparisons.

For partitioned coupling, sweep rigid-to-deformable mass ratios of 1:10, 1:1, and 10:1 at 30, 60, and 120 Hz. Report exchange iterations, interface momentum residual, energy drift, and first unstable tick. [Timing and reporting protocol](benchmark.md)
