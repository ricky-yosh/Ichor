# Ichor

Ichor is a 2D and 3D game engine in development. People and agents build
games in **Blood** using a local project service, a command line client
and a native Rune editor. The service owns edits, history and permissions.
It stores projects locally with Blood's bsqlite.

## Try it on Apple Silicon

Install [Blood 0.0.19](docs/research/blood-setup.md). From this checkout,
create a project in a new directory.

```sh
blood pkg fetch
sh tools/build.sh desktop
build/ichor new "$HOME/Ichor Games/Lantern"
```

Choose **Connect to a session** in the editor. Try **Scene**, **Inspector**
and **Play**. Closing the editor keeps the service running. Use a second
terminal or close the editor to run these commands.

```sh
build/ichor status "$HOME/Ichor Games/Lantern"
build/ichor close "$HOME/Ichor Games/Lantern"
build/ichor open "$HOME/Ichor Games/Lantern"
```

[Getting started](docs/getting-started.md) covers headless use, trusted
code, project recovery and the development-only Debug CLI.
[Editor controls](editor/README.md) cover authoring, play and inspection.

## Development

The [creator workflow plan](PROGRESS/creator-workflows.md) covers Point & Tell,
playable previews before committing and composing music for games.

The [implementation queue](PROGRESS/queue.md) and [local work ledger](PROGRESS/work.md)
track implementation, reproducible checks and outstanding work across
the [milestones](PROGRESS/milestones.md). See the decision on
[Blood bsqlite for persistence and native Blood UI for the editor](docs/decisions-made/native-storage-and-ui.md). [Set up Blood and run its examples](docs/research/blood-setup.md)
on Linux x86-64 or macOS on Apple Silicon. [Target qualification](docs/research/blood.md)
and engine verification are still pending.

[Explore the engine design docs](docs/README.md)

[Implementation progress and readiness tracking](PROGRESS/README.md)
