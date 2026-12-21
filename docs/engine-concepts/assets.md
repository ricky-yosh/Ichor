# How does a file become part of a game?

An asset is content the game uses, such as a sprite or a sound. An artist
edits the source image. The [asset pipeline](../architecture/delivery/assets.md)
prepares a texture for the target. The packaged game can draw the sprite
without access to the artist's source tree.

Try tracing a single player image. Where does the artist edit it? Where does the running game look for it? What happens when the player first appears?

[Next · Trace a rename and reimport](../open-questions/tooling/assets.md)
