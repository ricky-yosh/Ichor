# Which responsibilities belong to the game?

Trace an input from device to visible result across several genres. Compare moving a character, selecting a unit, and navigating a menu.

In the [gate example](../../examples/animation.md), the platform reads
the key and the game selects the pose. Drawing the open gate leaves its
collision rule unchanged. Which responsibilities should a reusable game
system take over?

Identify the owner and the data crossing each boundary. Compare the
[current Blood systems](../../examples/editable-games.md#change-a-rule)
with the [runtime proposal](../../architecture/runtime/README.md).
