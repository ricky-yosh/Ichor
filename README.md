# Ichor

Ichor is a planned, full 2D and 3D game engine. It is code-first and
agent-first. People and agents build games in **Blood** against the same
[engine services](docs/architecture/README.md).

Start with the Blood backend, regular CLI and separate development-only
Debug CLI. The editor follows as a live client of that
[shared session](docs/decisions-made/engine-control.md).
[Milestones](PROGRESS/milestones.md) sequence the work across the full engine.

The [creator workflow plan](PROGRESS/creator-workflows.md) covers Point & Tell,
playable previews before committing and composing music for games.

The [implementation queue](PROGRESS/queue.md) and [local work ledger](PROGRESS/work.md)
track implementation against the proposed checks. The project selects
[Blood bsqlite for persistence and native Blood UI for the editor](docs/decisions-made/native-storage-and-ui.md). [Set up Blood and run its examples](docs/research/blood-setup.md)
on Linux x86-64 or macOS on Apple Silicon. [Target qualification](docs/research/blood.md)
and engine verification are still pending.

[Explore the engine design docs](docs/README.md)

[Implementation progress and readiness tracking](PROGRESS/README.md)
