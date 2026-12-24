# Which decisions can we make before qualifying Blood on a target?

**Early design sequence.** This outline explains why identity and timing
come before integration in the proposals. For current work use the
[decision queue](decision-queue.md) to review policy and the
[implementation queue](../../PROGRESS/queue.md) to find a task.

| Order of design | Design question | Evidence to collect |
| --- | --- | --- |
| 1. Identity and ownership | Distinguish live entity handles, persistent scene references, asset IDs, and session revisions. Trace duplicate, delete, save, and reload. | Blood’s type and lifetime rules inform handle representation. |
| 2. Composition and time | Specify how a subsystem registers services, expresses dependencies, and schedules work. Trace pause, step, rollback, and teardown. | Verify threading, cleanup, and callback support before selecting a scheduler or plugin ABI. |
| 3. Authoring and control | Describe typed operations, errors, headless tests, state synchronization, and debug capabilities. | Measure serialization and transport support on actual Blood targets. |
| 4. Subsystem integration | Compare libraries using the capability maps. Trace a source asset into an exported game and a player input through one simulation tick. | Build, call, and package each candidate on intended targets. Measure copies, latency, and memory under representative workloads. |
| 5. Cross-engine validation | Exercise 2D and 3D reference games, headless servers, tools, and an extension that adds a game-specific system. | Run interoperability, performance, and packaging checks with actual builds. |

The first review put [object identity](../open-questions/scope/object-identity.md)
before type registration and migration, scheduler ownership and session
edits. See the [dependency map](dependencies.md) for consumers. The
[milestones](../../PROGRESS/milestones.md) sequence evidence, including
[Blood probes](../../PROGRESS/blood-runs.md) and client checks.
