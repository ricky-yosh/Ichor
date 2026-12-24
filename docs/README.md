# Ichor engine design

To start building, follow [Getting started](getting-started.md).
Try an [empty game](examples/new-game.md), [the two example games](examples/editable-games.md),
[authored actors](examples/actors.md), [asset import](examples/import.md),
[animation cues](examples/animation.md), [physics and contacts](examples/motion.md),
[surface footsteps](examples/footsteps.md), [visual comparisons](examples/visual.md)
or [private replay](examples/recordings.md).

For backend checks, see [session storage and recovery](../storage/README.md),
[headless physics fixtures](../tests/physics/README.md) and
[published audio playback and replay](../tests/playback/README.md).

Ichor's [project direction](../README.md) is a code-first, composable 2D and
3D engine with shared development capabilities for people and agents.
**Start with the [full engine architecture](architecture/README.md)** and
[decision-to-check guide](../PROGRESS/decisions.md#approved-decisions).
Follow [game code](architecture/runtime/code-workflow.md) through the
[headless tools](architecture/tooling/README.md) before the editor.

| If you want to… | Open |
| --- | --- |
| Design or implement an editor interaction | [UI mockups and UX clips by task](design/README.md) · [Shared interactions](design/README.md#shared-interactions) |
| Find proposed checks and their prerequisites | [Progress index](../PROGRESS/README.md) · [Generated matrix](../PROGRESS/matrix.md) |
| Check current coverage against earlier decisions | [Alignment findings](../PROGRESS/alignment.md) · [Coverage](../PROGRESS/coverage.md) |
| Compare implementations and inspect the evidence | [Subsystem research guide](research/subsystems/README.md) · [Primary-source evidence register](research/architecture-evidence.md) |
| Trace both games from source to release | [Game-development workflows](architecture/game-development-workflows.md) · [Earlier integration audit](architecture/end-to-end-audit.md) |
| Locate a module or its integration boundary | [Module map](architecture/dependencies.md) · [Service checks](architecture/service-contracts.md) |
| Direct an agent, play before committing or compose music | [Point & Tell](architecture/tooling/point-and-tell.md) · [Playable previews](architecture/tooling/playable-previews.md) · [Music authoring](architecture/tooling/music-authoring.md) · [Acceptance plan](../PROGRESS/creator-workflows.md) |
| Author and audition sounds without starting a game | [Sound design proposal](architecture/tooling/sound-design/README.md) |
| Trace the first headless edit | [Regular CLI walkthrough](architecture/tooling/agent-contract-map.md#first-headless-edit) · [Dev-only Debug CLI](architecture/tooling/agent-debug.md) · [Control and preview data](architecture/tooling/session-design.md#control-and-preview-data) |
| Inspect, undo and redo agent edits | [Headless history](architecture/tooling/agent-discovery.md#scoped-history-fixture) · [Live editor and focus checks](architecture/tooling/canvas-contract-map.md#character-comparison-fixture) |
| Review preview settings and optional motion controllers | [Visual presets](architecture/presentation/presets/README.md) · [Character Control trial](research/physics/locomotion/README.md) |
| Review audit verdict and test coverage | [Adversarial audit](architecture/audit-verdict.md) · [Contract inventory](architecture/contract-audit.md) |
| Review detailed proposals and acceptance criteria | [Prioritized decision queue](architecture/decision-queue.md) |
| Decide what to design next | [Design sequence and Blood dependencies](architecture/design-sequence.md) |
| See which choices need an answer | [Open questions](open-questions/README.md) |
| Understand the engine concepts behind a choice | [Engine concepts](engine-concepts/README.md) |
| Check what we know about Blood | [Language evidence](research/blood.md) · [Verification experiments](research/blood-verification.md) |
| Find an agreed choice and its reasoning | [Decisions made](decisions-made/README.md) |

Keep each page focused on one question, concept, observation, or decision. When a folder grows hard to scan, group related pages under a name that tells the reader what they’ll find.
