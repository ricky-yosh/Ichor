# Full engine architecture

Ichor’s design starts with a Blood application whose developer chooses and composes engine capabilities in code. Bevy provides a precedent for composing systems and sharing infrastructure between 2D and 3D. The maps below propose boundaries for Ichor. [Bevy engine overview](https://bevy.org/) · [Accepted decisions](../decisions-made/README.md)

| Follow this responsibility | Design area |
| --- | --- |
| Represent a world, run systems, persist it, add game behavior | [Runtime, serialization, scripting, and extensions](runtime/README.md) |
| Draw a frame, animate a character, display and interact with UI | [Rendering, animation, and UI](presentation/README.md) |
| Respond to devices, simulate motion, mix sound, connect players | [Input, physics, audio, and networking](simulation/README.md) |
| Import source content, adapt to a target, package a playable build | [Assets, platforms, and distribution](delivery/README.md) |
| Author, inspect, test, and debug with a person or agent | [Tooling and shared sessions](tooling/README.md) · [Planned Tear scene-edit pilot](tooling/tear-scene-edits.md) |
| Direct an agent, play a change or compose for a game | [Point & Tell](tooling/point-and-tell.md) · [Playable previews](tooling/playable-previews.md) · [Music authoring](tooling/music-authoring.md) |

**Review next** · [Prioritized decision queue](decision-queue.md) · [Performance budgets](performance-design.md)

**Earlier reviews** · [Integration audit](end-to-end-audit.md) · [Audit verdict](audit-verdict.md) · [Historical inventory](contract-audit.md)

[Module map](dependencies.md) · [Service contracts](service-contracts.md) · [Decisions, milestones and checks](../../PROGRESS/decisions.md#approved-decisions)

Build the Blood backend, regular CLI and development-only [Debug CLI](tooling/agent-debug.md)
first. The editor joins as a [live client](tooling/reactive-canvas.md).
[Player UI](presentation/ui.md) belongs to games and has separate input
and delivery requirements.

**How the pieces meet.** Consider an animated door. An importer turns its authored model and clip into loadable assets. A scene refers to those assets by identity. An input action or network command requests that the door open. Game code changes the world at a scheduled point. Animation samples the clip, rendering consumes a pose, and audio consumes a sound event. A headless test can inspect the door and advance time through the same backend the editor uses.

**Design next.** Start with identity, then trace editing, saving, loading and exporting the door. Use the [design sequence](design-sequence.md) for review order and the [milestone map](../../PROGRESS/milestones.md) for the evidence each stage needs. See the [readiness findings](../../PROGRESS/readiness-audit.md) for changes since the earlier audits.

[Browse research for every subsystem](../research/subsystems/README.md) · [Compare prior art for tooling, replay, and backend reuse](../research/architecture-precedents.md)
