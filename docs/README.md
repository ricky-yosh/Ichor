# Ichor engine design

[Run a local project](getting-started.md) from the editor or terminal.
For a working game, try [Lantern Vault or Signal Ridge](examples/editable-games.md).
See [beta workflows and limits](../PROGRESS/implementation.md#beta-workflows)
for what you can do in this checkout.

## Make a game

| Task | Guide |
| --- | --- |
| Start from scratch | [Empty 2D or 3D project](examples/new-game.md) · [Game loop and assets](engine-concepts/README.md) |
| Define game rules | [Actor properties](examples/actors.md) · [Custom components](examples/components.md) |
| Add content and movement | [Import assets](examples/import.md) · [Animate a gate](examples/animation.md) · [Physics and contacts](examples/motion.md) · [Footsteps](examples/footsteps.md) |
| Edit with another writer | [Editor controls](../editor/README.md) · [Separate CLI writers](getting-started.md#work-with-separate-writers) · [Point & Tell, previews and Music](../PROGRESS/creator-workflows.md) |
| Check a change | [Record and replay](examples/recordings.md) · [Compare frames](examples/visual.md) |
| Share a local build | [Package and install](getting-started.md#package-and-install-locally) · [Ichor Player](../player/README.md) |

## Work on Ichor

- **Find a task.** Start with the [implementation queue](../PROGRESS/queue.md).
  Follow its ID to [code, tests and gaps](../PROGRESS/implementation.md).
- **Trace a design.** Check the [approved decisions](decisions-made/README.md),
  then open the relevant [architecture area](architecture/README.md).
  For editor work, use the [UI mockup and interaction clip](design/README.md) for the task.
- **Check the result.** Follow the [contributor guide](../AGENTS.md#everyday-checks)
  and [progress workflow](../PROGRESS/README.md) to run checks and record evidence.

[Design and review history](history.md)
