# Open a gate from a v2 game system

Press **E** to raise the gate by two scene units over four fixed ticks.
The sprite changes from red to green when the gate opens. A live run and
a packaged game use the same events and published clip.

## Bind the gate

1. In a v2 project, import [gate.json](../../tests/animation/gate.json)
   as an `animation` with asset ID `gate`. For a two-cell texture, save
   `P3 2 1 255 255 0 0 0 255 0` as a plain-text PPM and import it as
   `texture`. Prepare and publish both in one generation.
2. Put the texture on a transform-bearing scene object. This example uses
   the default `root`. Put the animation on a separate controller and add
   a `Reference` to `root` on that controller. The
   [asset walkthrough](../../tests/animation/README.md) and
   [CLI script](../../integration/animation_tests.blood) show these operations.
3. In a dedicated example project, use the following system in
   `src/game.blood`. In `module.json`, set `game.dimension` to 2 and
   `game.systems` to
   `[{"id":"gate","reads":["actors"],"writes":["actors","events"]}]`.
   For an existing game, add the system in the same order in both places
   and replace `"root"` with your gate's object ID.

```blood
namespace game

priv fn gate(input: GameInput, prior: GameOutput, mut out: Changes) {
    let .Some(door) = actor(input, prior, "root") else { return }
    if input.action == "interact" {
        door.value = 1
    } else if door.value > 0 && door.value < 4 {
        door.value += 1
    }
    if door.value == 0 { return }
    out.events.push(.{ name: "anim.play.open", target: door.id.clone(), value: door.value })
    out.put.push(move door)
}

pub fn register() -> Vec<System> {
    [.{ id: "gate", update: gate }]
}
```

Rebuild the project. With the default controls, **E** followed by **.**
three times opens the gate. Each subsequent tick repeats frame 4 to keep
it open. The example reserves the actor's `value` field for its animation
clock. To make the opening passable, update `door.solid` in game code too.

## Choose a pose for one tick

Each command is a `GameEvent` in a system's `out.events`. Address the
actor that owns the visual binding. A nonempty `target` takes precedence
over `source`. A spawned actor with a visual `prototype` inherits the
prototype's direct animation binding and accepts its own commands.

| Events on the actor | Meaning of `value` |
| --- | --- |
| `anim.play.<clip-id>` | Select the named clip at a nonnegative local tick. Looping clips wrap. Other clips hold the last key. |
| `anim.blend` | Set the graph's blend weight from 0 to 1000 at the current game tick. |
| Both | Sample the named clip at its requested tick and crossfade from the authored graph using the blend weight. At 500 the stepped sprite switches to the selected clip. |
| Neither | Use the authored graph and its default blend at the current game tick. |

For example, emit `anim.play.open` at 4 and `anim.blend` at 500 to lift
the gate halfway and show the green sprite. Emitting only `anim.blend`
at 500 instead mixes the two graph branches at the current game tick.
A 3D mesh uses the same commands. Its model-space joints drive descendants
whose object IDs match the joint names.

Use a case-sensitive clip ID of 1–86 ASCII letters, digits, dots, colons,
hyphens or underscores. The `anim.play.` prefix counts toward the 96-byte
event-name limit. The game accepts at most 64 events in one tick across
all systems. Invalid event names or actor references can reject the tick.
Within a valid tick the last recognized play and blend commands each win
in system and event order. Unknown clips, negative values, blends above
1000, untargeted events and actors without a binding have no effect.

The game owns time. Emit commands every tick to hold a pose, advance
a clip, or play it backward by decreasing its local tick. Stopping the
commands returns to the graph. Drawing consumes no markers and never
applies root displacement to the actor or moves its collision shape.
Replaying the same committed state reproduces the pose. Only clips in
the bound, published animation are available to these commands.

For a complete editable project with an idle/walk actor, see
[Build and edit an animated explorer](actor-motion.md).
