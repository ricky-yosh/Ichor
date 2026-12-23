# Set gameplay properties in a scene

Give the player eight charges. Each shot spends one charge. The scene
stores the starting count and the game's Blood system decides how to use it.

[Build Ichor](../getting-started.md#build) and run these commands from the
checkout. Use new folders for Beacon and its installation. This example
replaces the starter's game logic in Beacon.

## Give the player an Actor

```sh
game="$HOME/Ichor Games/Beacon"
build/ichor new "$game" --headless --template roguelike
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
build/ichor --endpoint "$endpoint" --json edit.apply - <<'JSON'
{
  "target": "project", "project_id": "Beacon", "scene_id": "scene-main",
  "expected_revision": 0, "content_generation": "cg-1",
  "idempotency_key": "beacon-actor-v1",
  "commands": [{
    "op": "component.add", "object": {"object_id":"root"}, "type": "Actor",
    "value": {
      "shape": "ball", "color": 4032967423, "solid": true, "layer": 4,
      "health": 8, "value": 25, "visible": true
    }
  }]
}
JSON
build/ichor --endpoint "$endpoint" --json session.snapshot \
  '{"project_id":"Beacon","scene_id":"scene-main"}'
```

Look for the `actor` field on the root object in the snapshot. For an existing
project, use the project ID, revision and content generation returned by
`session.info`. To change a field, use a fresh idempotency key and replace
the command in the array with, for example,

```json
{"op":"component.set","object":{"object_id":"root"},"type":"Actor","field":"health","value":12}
```

An Actor needs a Transform. In a Scene@2 game, objects with a Transform
already have a runtime actor. Adding the component sets its initial values.

| Field | Default | Meaning |
| --- | --- | --- |
| `shape` | `""` | Choose `"box"` or `"ball"`. An empty solid shape uses a box for queries. |
| `color` | `0` | Packed RGBA as an unsigned integer. Here `0xf06232ff` is orange. Zero uses the default palette. |
| `solid` | `false` | Include the actor in physics queries. Game code decides how to respond to hits. |
| `layer` | `1` | Bit mask for queries. A solid actor needs at least one bit set. |
| `health`, `value` | `0` | Signed integers for your rules. |
| `visible` | `true` | Draw the actor. Hidden solid actors still receive query hits. |

Shape and color supply fallback graphics. Existing sprite or mesh assets
keep their own appearance. The transform supplies position, rotation and
scale. A 2D game's positions must have zero Z.

## Read the settings in game code

The [starter games](editable-games.md) reset player properties on the
first tick. Replace those systems with one that reads the player, changes
health and reports both numbers. Keep the generated `src/entry.blood`.

```sh
cat > "$game/module.json" <<'JSON'
{
  "id": "game.systems", "version": 1, "api": 2, "dependency": "ichor.runtime@2",
  "schema": "Scene@2", "capability": "scene.write", "phase": "fixed.update",
  "roots": ["scene-main"],
  "game": {
    "dimension": 2, "state_schema": "Beacon@1",
    "systems": [{"id":"pulse","reads":["actors"],"writes":["actors","hud"]}]
  }
}
JSON
cat > "$game/src/game.blood" <<'BLOOD'
namespace game

priv fn pulse(input: GameInput, prior: GameOutput, mut out: Changes) {
    let .Some(hero) = actor(input, prior, input.world.player_id) else { return }
    if input.action == "fire" && hero.health > 0 { hero.health -= 1 }
    out.hud = .Some(["Health ${hero.health}  Value ${hero.value}"])
    out.put.push(move hero)
}

pub fn register() -> Vec<System> {
    [.{ id: "pulse", update: pulse }]
}
BLOOD
build/ichor build "$game"
build/ichor play "$game" --actions f
```

With the original eight charges, the first shot prints
`Health 7  Value 25`. Each new launcher run starts from the authored scene.

## Install and resume

Use the appropriate license and notice for your files. Only run native
game code you trust. This example packages your local build.

```sh
digest=$(build/ichor package "$game" --license CC0 --notice "Beacon example" | sed -n 's/^Package //p')
build/ichor close "$game"
install_dir="$HOME/Ichor Games/Beacon-install"
build/ichor-install install "$install_dir" "$game/.ichor/exports/$digest" "$digest"
build/ichor-install play "$install_dir" "$digest"
```

Enter `f` and then `q`, pressing Enter after each. Run the last command
again and fire once more. The first session starts from the packaged eight
charges. The next session resumes with seven and drops to six. The authored
scene still contains eight.
