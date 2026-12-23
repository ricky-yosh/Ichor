# Define a component for your game

The Treasure example gives the player a reward on the first press of E.
The scene defines the number of coins and whether the reward is rare.
The game doubles rare rewards. Change the amount without changing Blood code.

## Run Treasure

[Build Ichor](../getting-started.md#build) and run the following commands
from the checkout. Use an empty or new folder named Treasure. The two
copies replace only the generated template's module and game rules there.

```sh
game="$HOME/Ichor Games/Treasure"
build/ichor new "$game" --headless --template 2d
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
build/ichor --endpoint "$endpoint" --json edit.apply - < docs/examples/loot.json
cp docs/examples/loot-module.json "$game/module.json"
cp docs/examples/loot.blood "$game/src/game.blood"
build/ichor build "$game"
build/ichor play "$game" --actions ee --record "First chest"
```

Expect `Wallet 10` after the two presses. The second press has no effect.
The [scene command](loot.json) attaches `Loot@1` to Root. The
[module](loot-module.json) declares `components` in the system's reads.
The [collect system](loot.blood) calls
`input.component<Loot>(hero.id, "Loot@1")` to decode the values into
the game's Blood type. A missing or incompatible component returns
`None`. The wallet changes during play and the scene keeps its original
settings.

## Change the amount

Inspect the current project and copy its revision and content generation.
For the commands above the first edit produced revision 1.

```sh
build/ichor --endpoint "$endpoint" --json session.snapshot \
  '{"project_id":"Treasure","scene_id":"scene-main"}'
build/ichor --endpoint "$endpoint" --json edit.apply - <<'JSON'
{
  "target":"project", "project_id":"Treasure", "scene_id":"scene-main",
  "expected_revision":1, "content_generation":"cg-1",
  "idempotency_key":"treasure-coins-8",
  "commands":[{"op":"component.set", "object":{"object_id":"root"},
               "type":"Loot@1", "field":"coins", "value":8}]
}
JSON
build/ichor play "$game" --actions e
build/ichor close "$game"
```

This time the wallet holds 16. A new run uses the new scene revision.
Existing runs keep their original values. Saved games check the pinned
component data when reopening. If an update changes that data, keep the
old installation and try the update in a new folder.

## Design your own data

Every custom component needs a Transform on the same object. Begin the
type name with a letter. Use up to 48 ASCII letters, digits and underscores
followed by `@` and a positive version number of up to nine digits.
Field names follow the same rule without the version. Instances of the
same type in one scene share the same fields, order and constraints.
Use a new version for an incompatible change.

| A field's `constraint` | A value in `values` |
| --- | --- |
| `{"Integer":{"min":1,"max":100}}` | `5` |
| `"Flag"` | `true` |
| `{"Text":{"max_bytes":32}}` | `"gold"` |
| `{"Vector":{"length":2}}` | `[1.0,-2.5]` |

The service accepts 1–32 fields per component, text up to 4,096 bytes,
and vectors of 1–64 finite numbers. Keep each values object within 16 KiB,
each object within 16 custom components and all component records in a
scene within 256 KiB. A failed edit leaves the previous values intact.

Use `component.remove` with the object and type to detach a component.
In an opened live world, `world.describe` returns its registered schemas
and `world.query` accepts a filter such as `{"required":["Loot@1"]}`.
The live query returns typed ECS values. The project, game SDK and
inspector use plain JSON field values. The
[launcher scenario](../../integration/workflow_authoring_tests.blood) follows Treasure
through a live query, packaging, replay and installed play.
