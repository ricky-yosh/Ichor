# What happens during a frame?

A game loop repeatedly gives the game a chance to receive input, advance its state, and show the result. A frame is one image presented to the player. A simulation update is one step in game time. Their rates can differ.

Try [Lantern Vault](../examples/editable-games.md#lantern-vault) in the
terminal. Press **D** to move right one tile. The game reads the action,
updates the player's position and draws the player in the new cell.
Press **.** to let time advance without moving.

While the game is [paused](../decisions-made/engine-control.md#pausing-a-live-world),
the editor can still draw a door moved by a person or agent. The
[next Step](../architecture/tooling/agent-debug.md#paused-door-check)
advances simulation and uses the input assigned to that tick.

See [one animation over four ticks](../examples/animation.md) or compare
[timing policies](../open-questions/runtime/frame-timing.md).
