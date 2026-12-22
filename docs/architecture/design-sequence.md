# Which decisions can we make before qualifying Blood on a target?

| Order of design | Work we can do now | Evidence needed for implementation |
| --- | --- | --- |
| 1. Identity and ownership | Distinguish live entity handles, persistent scene references, asset IDs, and session revisions. Trace duplicate, delete, save, and reload. | Blood’s type and lifetime rules inform handle representation. |
| 2. Composition and time | Specify how a subsystem registers services, expresses dependencies, and schedules work. Trace pause, step, rollback, and teardown. | Verify threading, cleanup, and callback support before selecting a scheduler or plugin ABI. |
| 3. Authoring and control | Describe typed operations, errors, headless tests, state synchronization, and debug capabilities. | Measure serialization and transport support on actual Blood targets. |
| 4. Subsystem integration | Compare libraries using the capability maps. Trace a source asset into an exported game and a player input through one simulation tick. | Build, call, and package each candidate on intended targets. Measure copies, latency, and memory under representative workloads. |
| 5. Cross-engine validation | Exercise 2D and 3D reference games, headless servers, tools, and an extension that adds a game-specific system. | Run interoperability, performance, and packaging checks with actual builds. |

**First design review.** Decide [what an object reference identifies](../open-questions/scope/object-identity.md). Then define type registration and migration, followed by scheduler ownership and session edit semantics. See the [dependency map](dependencies.md) for downstream consumers.

For delivery order see [M0–M8](../../PROGRESS/milestones.md). The Blood backend, regular CLI and dev-only Debug CLI precede the editor.

The sequence describes dependencies between decisions. All subsystem families remain in product scope. [Blood evidence](../research/blood.md)

The [prioritized decision queue](decision-queue.md) expands these stages into reviewable proposals and future contract tests.
