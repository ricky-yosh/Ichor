# Animate a published scene

[beacon.json](beacon.json) is an editable two-frame clip. Run
`blood test integration/animation_tests.blood --engine native` against a matching CLI and service in
`build/`, or set `ICHOR_BIN_DIR` to their directory. The test creates a
temporary project, imports the clip and a red/green texture, publishes both,
attaches them to the scene, and checks the sampled pose and rendered pixels.
It then revokes the clip and checks that both reads fail.

## Use your own asset

1. Start with the beacon. Keep `format` at `ichor.animation/1`. Set
   `graph.id` to the asset ID and increment the graph and edited clip versions.
   Each key lists one local transform per joint in parent-first order.
   An empty transform means identity. Positive Y points down on the scene
   canvas. A 3D graph uses XYZ translation, uniform scale and a unit quaternion
   whose vector part is `rotation.axis` and scalar part is `rotation.w`.
2. Use `asset.import` with kind `animation`, the file's UTF-8 bytes and
   the asset's license, notice and distribution permission. Import the
   texture or mesh separately. Run `content.prepare` and `content.publish`.
   Pin the returned generation. The content revision used for import can
   differ from the scene revision used for sampling.
3. Attach the texture or mesh to the target with `asset.reference`. Attach
   the animation to another object and add a `Reference` component with
   `target` set to the visual object. Without a reference the animation
   drives its own subtree. A descendant whose object ID matches a non-root
   joint name follows that joint. A scene document can instead list the
   animation beside the visual asset on the same object.
4. Call `animation.sample` with `project_id`, the current scene
   `expected_revision`, `content_generation`, `asset_id` and `tick`.
   Optional `alpha` interpolates from the previous tick (0) to the selected
   tick (1, the default). `blend` overrides the graph's blend for this read.
   The reply includes the product hash, selected clip, pose, markers and
   root delta. A read leaves project and live playback cursors untouched.

Atlas cells use zero-based indices across each row, from the top left.
The texture must divide evenly by the atlas grid. Sprite changes are discrete.
For a looping clip the end tick samples the first pose and reports markers
on the last tick. Markers and root motion describe the selected fixed tick
regardless of presentation alpha.

## React to game events

[Open an animated gate](../../docs/examples/animation.md) from a v2 game
system. The example uses [gate.json](gate.json) for per-actor playback
and crossfades in both live runs and packaged games.

## Drive a simulation

Use `ichor.animation.bind(content, generation, asset_id)?` for each runtime
instance. Call `runtime.step(content, tick, .None)?` with increasing fixed
ticks. Use `.Some(weight)` to override the authored blend. A kinematic body
consumes `exchange.author(origin, frame)?` before the physics step. A
simulated body publishes its resolved pose through `exchange.consume`
afterward. The visual pose excludes extracted root displacement.

Use `frame.events` for gameplay and `frame.effects` for one-time delivery.
`runtime.rewind(tick)?` discards interpolation history while retaining
committed effects. A new publication takes effect on explicit
`runtime.adopt(content, generation)?`. Rights revocation stops playback
and presentation even on a retained generation.

The authored format accepts up to 1 MiB of source and 1 MiB after expansion,
128 joints, 32 clips, 128 graph nodes, 4096 keys, 8192 local key transforms
and 256 markers. A single advance supports at most 4096 ticks and 4096
markers. Split longer intervals into smaller steps.
