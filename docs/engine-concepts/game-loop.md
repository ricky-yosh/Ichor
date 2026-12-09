# What happens during a frame?

A game loop repeatedly gives the game a chance to receive input, advance its state, and show the result. A frame is one image presented to the player. A simulation update is one step in game time. Their rates can differ.

Imagine holding the right arrow. Input supplies the direction, the game updates the player's position, and drawing uses that position to place the player on screen.

**Design question** [How should game time advance?](../open-questions/runtime/frame-timing.md)
