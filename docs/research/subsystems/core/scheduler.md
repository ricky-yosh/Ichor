# Scheduling and concurrency

**Recommendation for review.** Specify ordering, access conflicts, and external edit boundaries. Compare a serial reference schedule with parallel execution using the same input log.

## Role and dependencies

The scheduler advances authoritative game state and coordinates work across engine plugins. It depends on typed system access to world state, a clock/tick model, lifecycle boundaries for deferred changes, and a worker-execution abstraction. Rendering, physics, audio, networking, and tools each need a clear schedule boundary; none should rely on incidental thread or registration order.

## Capability map

- Register systems into named schedules and stable, public system sets; allow private implementation details to change.
- Declare or infer resource/component reads and writes, then derive conflict edges and parallel-ready work.
- Support both task parallelism (independent systems) and data parallelism (one system over disjoint entity batches), with explicit serial/exclusive escape hatches.
- Define startup, fixed simulation, variable/frame update, extraction/presentation, and maintenance/tooling work as distinct execution contexts. Exact built-in phases remain a design question.
- Provide pause, single-step, step-N, time scale, bounded catch-up, and deterministic virtual-time stepping.
- Apply structural commands and external tool edits at named synchronization points.
- Explain the schedule as an inspectable graph: system/set identity, declared access, dependency/conflict reason, execution lane, duration, and cycle/ambiguity diagnostics.
- Expose the same stepping and inspection controls to headless runs, tests, replay, CLI, RPC, and GUI.

## Prior art and reusable patterns

**Bevy** derives system access from parameters, schedules compatible systems in parallel, and lets applications express dependencies at system or set level. Its documentation stresses that unspecified conflicting systems may run in arbitrary order and that hidden state such as interior mutability can evade access tracking. System sets are explicitly described as a stable integration surface for plugins. Its `FixedUpdate` schedule separates fixed-rate simulation from normal update work. See [system scheduling](https://docs.rs/bevy/latest/bevy/ecs/system/), [system sets](https://docs.rs/bevy/latest/bevy/ecs/schedule/trait.SystemSet.html), [schedule configuration](https://docs.rs/bevy/latest/bevy/ecs/schedule/trait.IntoScheduleConfigs.html), and [fixed time](https://docs.rs/bevy/latest/bevy/time/struct.Fixed.html).

**Flecs** is another established ECS with a pipeline that can partition systems into worker stages; its [pipeline documentation](https://www.flecs.dev/flecs/md_docs_2Systems.html) is useful for evaluating query-driven scheduling and synchronization points. **Unity's Job System** uses explicit job dependencies and safety checks around native containers, a useful alternative when language-level access inference is unavailable ([job dependencies](https://docs.unity3d.com/Manual/JobSystemJobDependencies.html), [NativeContainer safety](https://docs.unity3d.com/Manual/JobSystemNativeContainer.html)). These are patterns to evaluate, not selected dependencies.

For time control, the fixed-step accumulator separates simulation cadence from render cadence and may interpolate presentation between states; it also requires an overload policy to avoid unbounded catch-up. See [Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/). Godot exposes independent physics and frame callbacks and caps physics steps per rendered frame to avoid a spiral of death, with the tradeoff that the simulation can fall behind wall time ([physics process](https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html), [MainLoop](https://docs.godotengine.org/en/stable/classes/class_mainloop.html)).

## Options and tradeoffs

| Choice | Benefits | Costs / risks |
| --- | --- | --- |
| One global schedule graph | Cross-plugin optimization; dependencies visible in one place | Large graph and implicit coupling; phase semantics can become opaque |
| Several named schedules with explicit handoffs | Clear fixed/frame/render/tool boundaries; simpler reasoning and permissions | Reduced optimization across boundaries; boundary copies/syncs can cost |
| Automatic access inference | Ergonomic plugin composition; safe conflict detection; parallelism found without hand-written jobs | Depends on Blood exposing usable type/access metadata; hidden mutation still needs discipline |
| Explicit read/write declarations | Can work with opaque or foreign systems; straightforward audit | Verbose and easy to lie; less type-safe |
| Opportunistic parallel execution | Throughput and work-conserving scheduling | Completion order can vary; stable replay must constrain effects/order |
| Deterministic execution mode | Reproducible tests, replay, lockstep and agent diagnosis | May serialize work or require deterministic reductions and controlled dependencies; bitwise cross-platform determinism is a separate, harder contract |

## Proposed direction (not an approved decision)

Use a dependency graph of typed systems and public semantic sets, with read/write access metadata used to find parallel work and explicit constraints used only for real dataflow. Prefer several named schedules for lifecycle boundaries over one giant schedule, while allowing each schedule's internal graph to optimize in parallel. Make ordering ambiguity, cycles, undeclared access, and deferred-command barriers visible and actionable. Provide a manually controlled stepping mode for repeatable local/headless tests, while documenting separately whether it promises same-machine reproducibility, cross-platform reproducibility, or network lockstep; fixed timestep alone does not promise determinism.

Treat the scheduler as the shared execution service, not a scripting-only feature. Engine and game systems should use the same registration, tracing, stepping, and diagnostics path. Tools enqueue state changes through explicit boundary commands rather than mutating the world concurrently with execution.

## Agent-native diagnostics

Typed RPC/CLI should let an agent list schedule labels and systems; inspect reads/writes, conditions, dependency paths, and why two systems cannot run together; detect cycles and unordered conflicting access; pause, single-step, run a bounded number of ticks, set virtual time, and capture per-system timing; and produce a machine-readable trace tied to stable system identities. Diagnostics must say whether an observed order is guaranteed or incidental. Headless stepping should use the same authoritative world and schedule as interactive play so bug reports/replays are actionable without GUI operation.

## Blood gates and open questions

Blood's release/specification is needed before choosing function adapters, static access inference, generic query parameters, module/plugin registration, closure/callback representation, worker safety bounds, async/task integration, or hot reload. Keep the semantic scheduler contract independent from those bindings. Confirm ABI and thread/runtime behavior before considering C/C++ scheduler or physics libraries.

Open decisions: schedule boundary taxonomy; whether access declarations are inferred, explicit, or hybrid; worker pool and data-parallel API; structural mutation barrier semantics; deterministic-mode guarantee and scope; catch-up/drop/slowdown policy; and whether render extraction or other subsystems run on a separate world snapshot. These depend partly on the world representation and Blood capabilities, and should be decided in dependency order rather than by selecting a game-specific loop.

## Primary evidence

- [Bevy system model and ambiguity](https://docs.rs/bevy/latest/bevy/ecs/system/)
- [Bevy public SystemSet integration pattern](https://docs.rs/bevy/latest/bevy/ecs/schedule/trait.SystemSet.html)
- [Bevy ordering and weak ordering semantics](https://docs.rs/bevy/latest/bevy/ecs/schedule/trait.IntoScheduleConfigs.html)
- [Bevy fixed time](https://docs.rs/bevy/latest/bevy/time/struct.Fixed.html)
- [Flecs systems and pipeline](https://www.flecs.dev/flecs/md_docs_2Systems.html)
- [Unity job dependencies](https://docs.unity3d.com/Manual/JobSystemJobDependencies.html) and [container safety](https://docs.unity3d.com/Manual/JobSystemNativeContainer.html)
- [Gaffer on Games: fixed timestep accumulator](https://gafferongames.com/post/fix_your_timestep/)
- [Godot fixed physics and frame processing](https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html) and [MainLoop step limits](https://docs.godotengine.org/en/stable/classes/class_mainloop.html)

Compare manual clock control, same-build replay, and cross-platform replay separately. [Independent review](../review.md)
