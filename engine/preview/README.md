# Compare a proposed edit

Review a batch with `author.batch.plan`. Use its commands, digest, revision,
content generation and a fresh idempotency key to start a private trial.
Each step sends one input to the original scene and the proposal. The
response identifies the mode and returns both `base` and `candidate`.

## Game mode

Use `preview.start_game` with the same fields as `preview.start`, plus
`game_build` from the active build's `build_digest` and `player_id` from
an existing object with a Transform on both sides. The session owner
needs edit and build permission and a trusted source directory.

Game mode supports exact builds of the `2d`, `3d`, `roguelike` and
`shooter` templates. Both sides use the engine's matching Scene@2
systems. Trials never compile or launch project code. A changed source,
unsupported module, stale build, changed scene or revoked product blocks
play. The owner can still discard the trial.

For a successful paired simulation step, `execution` in the result
identifies the trusted built-in template plugin. The host validates the
plugin before activation and removes its registrations at a safe point.
For the empty 2D template the two calls run the current and proposed
scenes. The [process check](../../integration/draft_tests.blood) reads the same
receipt.

```json
{
  "plugin": "ichor.template.2d",
  "calls": 2,
  "lifecycle": ["Discover", "Load", "Register", "Validate", "Activate", "Run",
                "Quiesce", "SafePoint", "Remove", "Deactivate", "Unload"]
}
```

The field is absent at launch. Treat a failed step as a rejection.
The host accepts no user-supplied library paths. To run a custom game,
review the source and use **Build and play** in a trusted session.

Send the last `base.tick` as `tick` with every `preview.step`. Both
sides advance together or both stay at their previous state. To interact
with a nearby object in the movement template, send

```json
{"trial_id":"<trial_id>","tick":0,"input":"interact"}
```

- Move with `left`, `right`, `up` or `down`. The legacy inputs `back` and
  `forward` mean left and right. Use `wait` for an idle tick.
- Use `turn_left`, `turn_right`, `fire`, `interact`, `dash`, `jump`, `aim`
  or `restart` when the template implements that action.
- Each side reports `game.tick`, `game.health`, `game.value` and
  `game.hud`. The compact player coordinates round local X and Y in 2D,
  or X and Z in 3D.
- `save` and `load` preserve one private game state per side. Loading
  restores each simulation clock. The trial tick keeps increasing so
  an old request cannot advance a restored state. `external` records
  a blocked write. These controls do not run a game tick.
- A game trial accepts up to 4,096 inputs. The Scene@2 limit of 256
  actors applies separately to each side, including game spawns.

## Geometry mode

Use `preview.start` to compare static geometry. The gold player starts at
(−2, 0) and moves one cell per tick on the Z = 0 plane. Use `forward`,
`back`, `up` or `down` to reach the green pickup at (2, 0).

- Each Transform without an Actor acts as a static unit crate, including
  beside an Actor. Scenes with only Transforms keep the doorway handles.
- An Actor uses its authored solidity, visibility, shape and scale. A
  hidden solid can still block movement. The player tests layer mask 1.
  Box collisions use axis-aligned half extents. A ball uses half the
  largest active axis. A solid with no shape uses a box.
- Both views switch to 3D together if an Actor is present and either scene
  uses a mesh, nonzero Z, X or Y rotation, or a depth scale other than one.
  Animation can affect the image while colliders stay fixed. Gameplay
  systems do not run in geometry mode.

## Render and finish

Send `preview.render` the trial ID, digest, current trial tick, `base` or
`candidate` side and a view. In game mode, specify only `width` and
`height` for the game's camera. Supply camera fields for a fixed comparison.
Only the original editor profile can read images. A pick on an object
created by the proposal uses its temporary ID. Runtime spawns have no
project selector. Each render checks current product rights.

`preview.accept` rechecks the reviewed edit against the current scene.
Only authored changes are committed. `preview.discard` drops both runs.
Restart closes open trials. Older trial records without a profile binding
can still load, but their receipts cannot be replayed.
