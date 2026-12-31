# Set a scene directional sun

`IchorSun@1` sets the direction of the scene's existing direct sunlight.
Its `direction` vector is in world coordinates and points from a lit surface
toward the light source. The renderer normalizes it, so its length has no
effect. A scene can have at most one sun. A zero vector or a
second component is rejected with no scene change.

Create an ordinary 3D project, open its local session, and attach the
component to the scene's `root` object. This example points the light from
above and toward negative Z. Check the snapshot if the project has a
different scene ID or revision before applying the edit.

```sh
game="$HOME/Ichor Games/Sunlit"
build/ichor new "$game" --headless --template 3d
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
build/ichor --endpoint "$endpoint" --json session.snapshot \
  '{"project_id":"Sunlit","scene_id":"scene-main"}'
build/ichor --endpoint "$endpoint" --json edit.apply - <<'JSON'
{
  "target":"project", "project_id":"Sunlit", "scene_id":"scene-main",
  "expected_revision":0, "content_generation":"cg-1",
  "idempotency_key":"scene-sun-1",
  "commands":[{
    "op":"component.add", "object":{"object_id":"root"},
    "type":"IchorSun@1",
    "value":{
      "fields":[{"id":"direction","constraint":{"Vector":{"length":3}}}],
      "values":{"direction":[0.0,-1.0,-1.0]}
    }
  }]
}
JSON
build/ichor build "$game"
build/ichor play "$game"
build/ichor close "$game"
```

The scene preview, live projection, terrain and packaged game all use this
same direction for direct shading and hard shadows. Existing materials keep
their current shading response, and unlit objects stay unlit. Scenes without
`IchorSun@1` keep the built-in daylight direction. The sun affects rendering;
it does not move objects or change game simulation.

## Adjust the finished image

Use a single `IchorPost@1` component to change the scene's CPU color
gain. In the inspector, edit the integer `gain`. Use 256 for identity,
128 for half, 512 for double. The accepted range is 0–4096. This changes
the displayed colors, leaving object IDs and gameplay alone. Compare the
same view and tick before and after with [visual captures](visual.md).
See the [CLI fixture](../../integration/grade_tests.blood) for the
component schema and guarded edits.
