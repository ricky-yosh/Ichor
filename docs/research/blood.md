# What do we know about Blood?

The [project README](../../README.md) names Blood as the intended language
for Ichor and its games. Use [Blood 0.0.26](blood-setup.md) for the current
checkout. Earlier Linux and macOS runs describe their recorded compilers.
Both platforms need their own qualification evidence for the current pin.

| Evidence to collect | Decision it would inform |
| --- | --- |
| Supported compiler targets and a working build | Which runtimes, editors, and headless tools can ship on each target |
| A documented platform API or working library call | How input and rendering reach the device |
| Documented lifetime and cleanup behavior | How engine resources are released |
| Foreign-call ABI, data layout, callback rules, and linker support | Whether a candidate library can be integrated and packaged reliably |
| Tasks, threads, and synchronization primitives | Which scheduler and audio callback designs are viable |
| Type metadata, code generation, and module support | How components and plugins publish schemas and register operations |

Compare [Blood 0.0.23 Linux observations](../../PROGRESS/blood-runs.md#blood-0023-on-linux)
and [CI history](../../PROGRESS/work.md#continuous-builds) with the target
under review. Record the source, version and limits of new observations.
See the [platform question](../open-questions/tooling/platform-access.md).

[Testing and verification in Blood 0.0.26](blood-verification.md) covers
the current runner, model checks and replay. Use the [current probe
instructions](../../tools/ci/README.md#reproduce-locally) for B-01 through B-08.
Development probes alone cannot qualify a target.

## Proposed qualification probes

For each probe, record a machine-readable result with the stable gate ID,
prerequisite IDs, compiler/runtime version, flags, target, environment
fingerprint, reproducible commands, expected and observed behavior, retained
logs and artifacts, and status (`pass`, `fail`, `unsupported` or `incomplete`).
Use `unsupported` for a capability the language or target explicitly lacks.
Use `incomplete` when evidence is missing.

| Gate | Minimal experiment | Unblocks |
| --- | --- | --- |
| B-01 Toolchain | Compile, test, link, package and debug a minimal program on the first target; repeat in CI | Target Q1 and build metadata |
| B-02 Layout and ownership | Inspect alignment, layout, move/borrow/copy semantics and cleanup across allocations and foreign handles | ECS storage, resource ownership |
| B-03 FFI | Call a small foreign library with structs, error handling, callbacks, allocator pairing and explicit teardown | Native backend adapter evaluation |
| B-04 Concurrency | Exercise supported tasks/threads, synchronization, cancellation, thread affinity and data visibility | Scheduler and audio/device policies |
| B-05 Schema | Register types with stable IDs, inspect fields or supply explicit generated/manual descriptors, serialize and migrate a sample | Asset/scene schema and typed tool discovery |
| B-06 Module lifecycle | Register a module, reject missing dependency, initialize and unwind partial failure; establish whether dynamic loading is supported | Plugin model and reload strategy |
| B-07 Host services and devices | Exercise the [local headless command path](blood-experiment-plan.md#sequencing-and-stopping-rules). Probe files, clocks, windows, graphics, audio, sockets and lifecycle per profile. | M3 local control and the applicable Q2 services |
| B-08 Profiling and numeric behavior | Measure timer overhead, check numeric modes, reproducibility across optimization settings, trace a representative workload | Performance, determinism and replay tiers |

If a feature is absent, evaluate a narrower supported contract or an
explicit manual adapter. Check runtime behavior, ownership enforcement,
reflection and loading on the selected build. WebAssembly and native
console targets need separate evidence.

The [platform qualification ladder](../architecture/delivery/qualification-design.md) consumes these probes explicitly: B-01 is required for Q1; B-02 through B-06 are prerequisites for the corresponding Q3 storage, adapter, scheduler, schema, and module claims; B-07 is required for Q2; and B-08 supplies the evidence policy for performance and replay claims. A probe marked `unsupported` can only qualify a profile that declares that capability absent and supplies an approved fallback; `incomplete` never qualifies a profile.

[Detailed experiment plan, success criteria and fallbacks](blood-experiment-plan.md) refines the same stable probes.
