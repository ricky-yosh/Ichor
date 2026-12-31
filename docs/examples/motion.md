# Move an actor with physics

Start a fresh [2D game](new-game.md) and turn its player into a puck.
The first tick places a floor beneath it. Press **A** or **D** to push
the puck and **J** to launch it away from the floor. A period advances
the simulation without sending a command.

## Build the example

[Build Ichor](../getting-started.md#build) and run these commands from the
checkout. Choose a new directory. The copy replaces the empty template's
movement system with [puck.blood](puck.blood).

```sh
game="$HOME/Ichor Games/Puck"
build/ichor new "$game" --template 2d --headless
cp docs/examples/puck.blood "$game/src/game.blood"
```

In `$game/module.json`, replace the value of `game.systems` with this array.
The system ID matches the entry in `register()`.

```json
[{"id":"puck","reads":["actors","motion"],"writes":["actors","motion","hud"]}]
```

```sh
build/ichor build "$game"
build/ichor play "$game" --actions .dj.
build/ichor play "$game"
build/ichor close "$game"
```

On the four-tick run, the puck moves right and leaves the floor. The HUD
reports `Previous contact: end` on tick four. In terminal play, enter one
key per line to inspect each step. After the first tick press **E** to
reset the puck two units above its starting point or **Q** to quit.
The HUD reads the
last committed tick. A pair reports `begin` on first contact, `stay`
while touching and `end` once on separation, despawn or release of both
bodies. Only pairs with at least one controlled actor generate contacts.

## Choose who moves an actor

Declare `motion` in a system's writes to send commands through
`out.motion`. Read the last tick's bodies and contacts through
`input.world.dynamics`. It starts as `.None`. The solver advances once
at `game.fixed_hz` after systems run. Probes see the resulting positions.
A body keeps its authority when you omit its command.

| Operation | Actor | Arguments |
| --- | --- | --- |
| `kinematic` | New or kinematic | Set `vector` to an absolute position. |
| `slide` | New or kinematic | Sweep by a relative `vector` and slide along blocking solids. |
| `root` | New or kinematic | Use the published animation's root delta. Omit both vectors. |
| `simulate` | New or kinematic | Set `vector` to the starting velocity for dynamic motion. |
| `impulse` | Dynamic | Apply `vector` as an impulse. |
| `velocity` | Dynamic | Set `vector` to the new velocity. |
| `correct` | Controlled | Supply the pre-step position in `vector` and a new `velocity`. |
| `release` | Controlled | Return the actor to ordinary game control. Omit both vectors. |

Supply three finite coordinates in each required vector, with magnitudes
at most `1e9`. In 2D, keep Z at zero. Gravity acts along positive Y at
9.81 units per second squared. A correction still runs the ordinary solver
step, including gravity and collisions. The body reports
`reset = "correction"` and `previous` equals its solved position.

Use `build/ichor play "$game" --actions .dje --capture puck.json` with a
new filename to see all three handoffs. In each frame inspect
`pin.origin.interval` and `pin.origin.reset`. The spawn and the correction
hold at their own tick. The two continuous frames use the previous and
current ticks at factor one. Nothing interpolates across a reset.

Controlled actors must be solid, have no transformed parent and use a
ball or box collider. An empty shape uses a box. Other solids provide
static colliders. Keep solid children out of moving hierarchies.

See [Gatehouse](gatehouse.blood) for a character that dashes diagonally,
stops at a closed gate and keeps moving along it. A motion writer needs
the adapter's cast capability at build time. A slide checks the staged
box and ball colliders before the step, with up to three sweeps. It does
not predict other bodies' motion or sweep a terrain height field. To take
over a dynamic actor, release it first and slide on a later tick.

For a fast dynamic body, set `sweep: "static"` on `simulate`. The
[thin-wall fixture](../../tests/physics/fast_body.blood) shows the exact
request. The reference adapter sweeps against static solids in 2D and 3D.
It handles up to four impacts per step. Moving targets, sensor crossings
and the path of an instantaneous correction are outside this guarantee.
The sweep stays active through impulses, corrections and save/load until
`release`. To disable it, release and simulate again without the field.
An unsupported sweep, including on the current XPBD adapter, rejects the
step with `game.sweep_unsupported`. Omission keeps discrete motion.

Send at most one command per actor and 256 commands per tick across all
systems. The game can set the initial pose when spawning an actor. Once
driven, leave position, rotation and scale to the host, including on the
release tick. Direct pose edits can resume on the next tick. Conflicting
writes reject the whole step.

For `root`, bind a [published animation](animation.md) to the actor or
its visual prototype. A system with a controlled actor named `runner`
can submit `out.motion.push(.{ actor: runner.id.clone(), op: "root" })`.
Each request applies the graph's XYZ displacement for the current fixed
interval using its published blend. Facing and scale do not remap the
displacement.

The host emits `anim.marker.<name>` with the actor as source once per
distinct marker name that tick. Use 1–84 ASCII letters, digits, periods,
hyphens, colons or underscores for the marker name. The game and markers
share a limit of 64 events. Avoid `anim.play.*` or `anim.blend` on that
actor and reserve its marker events for the host while requesting root
motion.
