# Build and edit an animated explorer

Create a playable 2D project with a small pixel explorer whose arms and boots
change pose while it walks. The builder writes the editable game source, a
transparent RGBA PNG atlas, and a published animation asset, then plays four
ticks, checks the explorer's changing masked silhouette, and verifies replay.

After building Ichor, run the builder with Python 3:

```sh
python3 tools/desktop/actor_motion.py "$HOME/Ichor Examples/Explorer"
```

Choose a new output folder. Open the `Explorer` project it creates. Press
**A** or **D** to move; `.` pauses the explorer and selects its idle pose.
The game system is in `src/game.blood`, the editable atlas is
`art/explorer.png`, and the clip graph is `art/explorer.animation.json`.

## Change the animation

The controller references the visual `root` object. Its published graph has
`idle` and `walk` clips. The game stores the walk phase in `Actor.value` and
emits `anim.play.walk` with the local clip tick while moving. It emits
`anim.play.idle` at tick 0 when standing. The visual phase and body movement
both follow the committed game tick, so replay selects the same atlas cell.

Edit the PNG cells to redraw the explorer. The atlas has three transparent
16 by 16 cells from left to right: idle, left step, and right step. The walk
clip loops every two ticks, alternating between the two step silhouettes with
one consistent palette. Edit the sprite indices and key ticks in
`art/explorer.animation.json` to change pose timing. Keep the animation asset
ID `explorer` and clip IDs `idle` and `walk`, or update the matching event
names in `src/game.blood`. Reimport changed assets and publish them before
playing the updated game.

The builder saves `explorer-frames.json` beside the project. It contains the
four captured game frames and their object masks for checking the selected
poses.
