# Start an empty 2D or 3D game

[Build Ichor](../getting-started.md#build), then run these commands from
the checkout. Choose a new or empty directory. Use `--template 3d` for a
third-person camera. Both templates use the same editable Blood source.

```sh
game="$HOME/Ichor Games/FirstGame"
build/ichor new "$game" --template 2d --headless
build/ichor build "$game"
build/ichor play "$game" --actions .dw
```

The first tick displays the player at the scene root. D moves right and
W moves forward. Starting at the origin, expect `[0.25,-0.25,0]` in 2D or
`[0.25,0,0.25]` in 3D. The HUD shows local coordinates even when the
camera follows the player.

Leave off `--actions` for terminal play. Each input advances one fixed tick.

| Key | 2D | 3D |
| --- | --- | --- |
| W / S | Up / down on Y | Forward / back along the player's heading |
| A / D | Left / right on X | Strafe left / right |
| E | Interact | Interact |
| . | Wait | Wait |
| Q | Quit | Quit |

For a playable pair with collision, a gate, sound and directional light,
[build Gatehouse](gatehouse.md) from the same two templates.

## Play with changed assets

A plain build uses the current published content. After editing a model,
painting a sprite or binding a sound, you can update the local content and
play without exporting a game. Check the scene rights first. Supply the
actual license and attribution for your scenes.

```sh
build/ichor build "$game" --with-assets --license "$license" --notice "$notice"
build/ichor play "$game" --actions .dw --record "Asset check"
```

This stages the scenes and their dependencies, publishes a local content
generation, then builds and activates the project code. Read the publication
and activation receipts separately. If compilation fails after publication,
fix the code and run a plain build against that generation. For a release
package, use [the package and install steps](actors.md#install-and-resume).

## Add an object

Open the editor for the running project with `build/ichor open "$game"`.
Connect to the session, select **Root** in **Scene** and choose **New child**.
Name it Lamp, review the edit and commit it. Set its local position to
`[1,0,0]` if needed. Run `build/ichor play "$game" --actions e`. The HUD
identifies the object and the game emits an `interact` event with the
player and target IDs.

E chooses the closest visible sibling or direct child within two local
units. Children move with their parent. To walk toward a stationary
object, create two children under Root and play one of them with
`build/ichor play "$game" --player OBJECT_ID`. Use the object's ID from the
inspector. Move the other child to a different position.

Each object with a Transform supplies its ID, name, nearest transformed
parent, local XYZ position, rotation in degrees and positive scale. Each
local component must be finite. Position magnitude per axis is at most
`1e9`, rotation magnitude at most 360,000 degrees and scale ranges from
0.0001 to 10,000 inclusive. These limits also apply without an Actor.
Keep Z at zero in 2D. In 3D, zero yaw faces +Z. A texture, material, mesh or scene
asset supplies the object's appearance. An object without a visual asset
or shape uses a ball for the player and a box for other visible actors.

The [actor settings](actors.md) let you set shape, color, visibility,
solidity, layer, health and value. The example preserves those settings.
Its movement system allows free movement through solids. Add a collision
rule in your game if you want walls to stop the player.

## Change the game

Edit `src/game.blood` inside the project directory. Try changing `STEP`
from `0.25` to `0.5` or adjust `REACH` to change the interaction radius.
Run `build/ichor build "$game"` again, then replay the same inputs.

The `game` section of `module.json` sets the dimension and fixed update
rate. When adding systems, keep their IDs and order in sync with
`register()` and declare each system's reads and writes. Leave the generated
`src/entry.blood` and `package.blood` files unchanged.

Close with `build/ichor close "$game"`. Keep the entire folder, including
the hidden scene and build directories. Reopen your own trusted code with
`build/ichor open "$game" --trust-code`. Compiled games run with your
account's permissions.

## Choose a starting actor

Set `starts` in the project’s `module.json` before rebuilding. Use the
object ID from the current scene snapshot, for example
`"starts":[{"scene_id":"scene-main","object_id":"obj-1-0"}]`.
Both project and installed play honor the authored target. Pass
`--player OBJECT_ID` to test another one. A missing declared target
blocks packaging. The [Gatehouse walkthrough](gatehouse.md) uses named
actions, a trigger, solid railings, an animated player and an audio cue.
