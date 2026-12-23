# Play a proposed edit

Start a private trial from an `author.batch.plan` digest and its reviewed
commands. Each `preview.step` sends the same input to the original scene
and the proposal. Move the gold player with `forward`, `back`, `up` or
`down`. Try to reach the green pickup at (2, 0). The player starts at
(−2, 0) and moves one cell per tick on the Z = 0 plane.

Use `preview.render` with the trial ID, digest, current tick, camera and
`base` or `candidate` side. Only the original editor profile can read the
images. A pick on a newly created object uses the proposal's temporary ID.
The renderer checks current product rights on every read.

## What the comparison shows

- Each Transform without an Actor acts as a static unit crate, including
  beside an Actor. Scenes with only Transforms keep the doorway handles.
- An Actor uses its authored solidity, visibility, shape and scale. A
  hidden solid can still block movement. The player tests layer mask 1.
  Box collisions use axis-aligned half extents. A ball uses half the
  largest active axis. A solid with no shape uses a box.
- The trial uses Scene@2 parent transforms and preserves the appearance of
  bound assets. Both views switch to 3D together if an Actor is present and
  either scene uses a mesh, nonzero Z, X or Y rotation, or a depth scale
  other than one. The player still moves on the same plane.
- Actor trials use the Scene@2 import limits, including up to 256
  transform-bearing objects. An unsupported layout fails before play.

## Isolation and acceptance

The trial reads authored data without loading project scripts or native
extensions. Colliders stay fixed at their authored positions. Animation
can affect rendered products. Gameplay systems that consume health, value
or events do not run. Saves and simulated external writes stay private.

`preview.accept` rechecks the reviewed edit against the current scene.
Only the authored changes are committed. `preview.discard` drops both
runs. Restart closes open trials. Older trial records without a profile
binding can still load, but their receipts cannot be replayed.
