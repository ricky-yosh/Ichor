# How does a file become part of a game?

An asset is content the game uses, such as a sprite or a sound. For a sprite, the authored image must be available in the built game, and the engine needs a way to turn its contents into something it can draw.

Try tracing a single player image. Where does the artist edit it? Where does the running game look for it? What happens when the player first appears?

**Design question** [How will the first game load its assets?](../open-questions/tooling/assets.md)
