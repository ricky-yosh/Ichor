# How does a file become part of a game?

An asset is content the game uses, such as a sprite or a sound. An artist
edits the source image. The [asset pipeline](../architecture/delivery/assets.md)
prepares a texture for the target. The packaged game can draw the sprite
without access to the artist's source tree.

Saving a new source, cooking a playable product and switching a running
game to it are separate. [Trace a new song ending](../architecture/tooling/song-and-level.md)
to see why the game can still play the old version after a save.

Try [importing a texture and material](../examples/import.md#try-a-texture-and-a-material)
or explore [rename and reimport questions](../open-questions/tooling/assets.md).
