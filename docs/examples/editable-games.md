# Make a game from an editable template

[Build Ichor](../getting-started.md#build), then run the commands below
from the checkout. Choose two new project folders. These games run the
Blood code in each project's `src/game.blood`. Omitting `--template`
keeps the original starter.

## Try both games with sound

After building the tools, run the [example builder](../../tools/desktop/examples.py)
with a **new** output folder in an existing directory.

```sh
python3 tools/desktop/examples.py "$HOME/Ichor Examples"
```

It creates both templates with the regular CLI, writes original scores
and sound effects through the project service, links them to game events
and packages each game. The two printed hashes identify these releases.

- In **Ichor**, use **Open project** and **Choose project folder…**. Select
  `Projects/Lantern Vault` or `Projects/Signal Ridge` inside the output
  folder. Review code access before building. In **Music**, open
  `roguelike-music` or `shooter-music` to change the score.
- In **Ichor Player**, [install a game](../../player/README.md#install-with-finder)
  from the corresponding folder inside `Playtests`. Use the hash from
  your own build. Choose **Sound on** to hear music and event effects.
  The copies in `Playtests` stay unchanged when you edit a project.

The commands below create separate projects with the same rules and
no linked scores.

## Lantern Vault

```sh
vault="$HOME/Ichor Games/LanternVault"
build/ichor new "$vault" --template roguelike --headless
build/ichor build "$vault"
build/ichor play "$vault" --actions dddddddde.
```

The keeper starts at the west side of a room. Walk right twice to reach
the brass key. Keep walking to collect it, cross the spikes and reach the
green gate. Press **E** to unlock it, then **.** to enter the next room.
The first crossing costs one health point. Try `dddxddde.` to dash over
the spikes instead.

Clear three rooms to win. A seeded draw places the key and rocks in later
rooms. The red wisp patrols a row. Face it along that row, fire, then wait
one tick for the hit. Lingering on spikes costs health each tick.
Try `dddd...r` to see defeat and restart with the same seed.

## Signal Ridge

```sh
ridge="$HOME/Ichor Games/SignalRidge"
build/ichor new "$ridge" --template shooter --headless
build/ichor build "$ridge"
build/ichor play "$ridge" --actions f.wwwddtf.
```

Fire, then wait. The pillar blocks the first shot. Walk forward three steps
onto the high deck. Strafe right twice, aim at the sentry, fire and wait.
The second shot clears the pillar and hits the target. The sight follows
the player's yaw. Aiming turns the player horizontally, so climbing to the
target's height matters.

The sentry fires every 12 steps. Use cover to intercept its shots or touch
the green repair cell after taking damage. Restart to try a different route.

## Controls

Leave off `--actions` to play in the terminal. Each action advances one
fixed tick. At the start, press **.** to see the room and instructions
without moving. The last column shows the action codes for
`run.play` over JSON-RPC.

| Keys | Lantern Vault | Signal Ridge | Codes |
| --- | --- | --- | --- |
| W A S D | Move up, left, down, right | Move relative to the camera | −3, −1, 3, 1 |
| Z / C | Turn a quarter turn | Turn 45 degrees | −2 / 2 |
| T / F | Aim along an axis or fire a bolt | Face the sentry or fire | 9 / 4 |
| E | Open the gate | Reload | 5 |
| X | Dash two tiles | Dash forward | 6 |
| J | Wait | Jump | 8 |
| . / R | Wait or restart | Wait or restart | 0 / 7 |
| Q | Leave the run | Leave the run | — |

## Change a rule

Open `$vault/src/game.blood` and change `FLOORS` from 3 to 1. Rebuild and
play the same route. The gate now ends the game.

```sh
build/ichor build "$vault"
build/ichor play "$vault" --actions dddddddde.
```

In Signal Ridge, change `VOLLEY` to adjust the time between sentry shots or
`MAGAZINE` to change the ammunition supply. Rebuild after editing.

Each function listed by `register()` receives the same tick input and the
earlier systems' changes. Use `actor`, `data` and `seed` to read that
combined state. A query observes the completed layout and returns its hit
on the next tick. Keep system IDs and order in sync with the `game.systems`
array in `module.json`. The generated `src/entry.blood` supplies the SDK.

```sh
build/ichor close "$vault"
build/ichor close "$ridge"
```

To reopen a game whose code you trust, use
`build/ichor open "$vault" --trust-code`. The compiler and game run with
your account's permissions.
See [project storage and trust](../getting-started.md#start-a-project).
