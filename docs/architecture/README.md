# Full engine architecture

Developers compose engine capabilities and define game behavior in Blood.
The [project service](../decisions-made/engine-control.md)
owns edits, revisions and permissions. The CLI and Rune editor use the same
JSON-RPC interface. The [installed player](../../player/README.md) runs a
packaged game with its own saves.

These pages include proposals for the [full 2D and 3D engine](../decisions-made/game-targets.md).
Check [approved decisions](../decisions-made/README.md) for commitments and
[the matrix](../../PROGRESS/matrix.md) for current coverage and test pointers.

## Find the owner

| Responsibility | Design area |
| --- | --- |
| Game code, identity, scheduling and saves | [Runtime](runtime/README.md) |
| Input, physics, audio and networking | [Simulation](simulation/README.md) |
| Drawing, animation and in-game controls | [Presentation](presentation/README.md) |
| Import, publishing, packaging and target support | [Delivery](delivery/README.md) |
| Editing, inspecting, debugging and testing | [Tooling and shared sessions](tooling/README.md) · [Source authoring](tooling/authoring/README.md) · [Editor design references](../design/README.md) |

Use the [module map](dependencies.md) and [service checks](service-contracts.md)
when a change crosses boundaries. For headless examples, try the
[physics fixtures](../../tests/physics/README.md) or [published audio replay](../../tests/playback/README.md).

## Trace a change

In the [gate example](../examples/animation.md), pressing **E** triggers
a game system. Over four ticks the system selects poses from a published
clip. The sprite rises and turns green. Making the opening passable
requires a separate change to the game rule. Follow the [process test](../../integration/animation_tests.blood)
or trace [both games from source to release](game-development-workflows.md).

For a shared edit, follow the [first headless edit](tooling/agent-contract-map.md#first-headless-edit),
the [two-client pilot](tooling/scene-edit-verification.md) and the
[editor comparison](tooling/canvas-contract-map.md#character-comparison-fixture).
Check [storage and recovery](../../storage/README.md) for persistence
and the [Debug CLI](tooling/agent-debug.md) for development-only controls.

## Review a proposal

The [decision queue](decision-queue.md) and [open questions](../open-questions/README.md)
identify unresolved choices. Compare [subsystem research](../research/subsystems/README.md)
and [primary sources](../research/architecture-evidence.md). Trace
[decisions to checks](../../PROGRESS/decisions.md#approved-decisions) before
reviewing [performance budgets](performance-design.md) or [target qualification](delivery/qualification-design.md).
