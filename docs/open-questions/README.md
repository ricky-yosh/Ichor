# Open questions

These are prompts for the [decision queue](../architecture/decision-queue.md).
Check [approved decisions](../decisions-made/README.md) and [current beta
behavior](../../PROGRESS/implementation.md#beta-workflows) before comparing
options. A working example can inform a decision while approval stays open.

| Area | Choices to explore |
| --- | --- |
| Engine architecture | [Capabilities and boundaries](scope/engine-responsibilities.md) · [Authored and live identity](scope/object-identity.md) |
| Agent and GUI collaboration | [Editing one running session](tooling/shared-session.md) |
| Creator workflow design | [Targeting, play isolation and composition tools](../research/creator-workflows.md) for the [approved workflows](../../PROGRESS/creator-workflows.md) |
| Qualification | [First scene](scope/first-game.md) · [Target device](scope/target-device.md) |
| Running a game | [Frame timing](runtime/frame-timing.md) · [Game and engine responsibilities](runtime/game-boundary.md) |
| Building a game | [Blood platform access](tooling/platform-access.md) · [Loading assets](tooling/assets.md) |

For the [M0 design review](../../PROGRESS/milestones.md#dependency-dag),
scope P0.1–P0.5 to the proposed scene and target and specify the evidence
required. Both [reference genres](../decisions-made/game-targets.md) are agreed.

When a choice is agreed, record the reasoning in [decisions made](../decisions-made/README.md)
and link the original question to its answer. Keep the [gate registry](../../PROGRESS/gates.json)
in sync.
