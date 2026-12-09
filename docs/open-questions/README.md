# Open questions

**Current decision:** [Should authored objects and live instances have separate identities?](scope/object-identity.md) See the [decision order](../architecture/design-sequence.md) for what follows. The subsystem pages identify alternatives and Blood-dependent questions. Reference scenes give us concrete validation cases.

| Area | Choices to explore |
| --- | --- |
| Engine architecture | [Capabilities and boundaries](scope/engine-responsibilities.md) |
| Agent and GUI collaboration | [Editing one running session](tooling/shared-session.md) |
| Reference validation | [Prototype scene](scope/first-game.md) · [Target device](scope/target-device.md) |
| Running a game | [Frame timing](runtime/frame-timing.md) · [Game and engine responsibilities](runtime/game-boundary.md) |
| Building a game | [Blood platform access](tooling/platform-access.md) · [Loading assets](tooling/assets.md) |

When a choice is agreed, write down the reasoning in [decisions made](../decisions-made/README.md). Replace its entry here with the next unresolved question and link the original question to its answer.

The [prioritized architecture decision queue](../architecture/decision-queue.md) organizes expanded proposals and evidence gates; the identity decision above remains pending.
