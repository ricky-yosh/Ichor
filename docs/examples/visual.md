# Review visual changes

Capture the frames from a short run of a trusted project. Check the
rendered pixels and object masks separately from [game replay](recordings.md).
Keep the files private. They contain the actual scene images, object IDs
and build details.

## Try a turn in the starter

Run these commands from the checkout after [building Ichor](../getting-started.md#build).
Use a new folder and new output names. The first run travels right twice.
The second turns up on tick two.

```sh
game="$HOME/Ichor Games/Frame review"
build/ichor new "$game" --headless
build/ichor build "$game"
build/ichor play "$game" --actions dd --capture first.json
build/ichor play "$game" --actions dw --capture turn.json
build/ichor close "$game"

build/ichor visual baseline first.json reference.json
build/ichor visual compare reference.json turn.json differences
```

The comparison works offline. Expect exit 1 for the turn. Open
`differences/report.json` for the first differing tick, bounds, hashes
and per-frame errors. The command also writes the first available
difference images as `exact.ppm`, `threshold.ppm` and `region-1.ppm`,
`region-2.ppm` and so on. A passing check has no difference image.

`--capture` accepts 1 to 128 noninteractive actions, including named
actions. Each action advances the private run once. The same service
captures its result at 192 × 120 without temporal history. The JSON
array has a 32 MiB limit. For a scene game, use `--record NAME` in the
same command to save a separate game recording.

## Check a particular object

By default the pixel tolerance is zero. To set it, save this example as
`policy.json` and pass `--policy policy.json` when creating a new baseline.
The starter player has object ID 1.

```json
{
  "absolute": 2,
  "relative_ppm": 0,
  "allowed_pixels": 0,
  "regions": [
    {
      "label": "player",
      "bounds": { "x": 0, "y": 0, "width": 192, "height": 120 },
      "subject": { "Object": { "0": 1 } }
    }
  ]
}
```

A pixel counts once if a channel exceeds both the absolute limit and
the relative limit in parts per million of the reference value.
`allowed_pixels` applies to each frame. A region checks membership of
an object or a color at every pixel inside its rectangle. Use
`{"Rgb":{"0":16711680}}` for red. Region checks still catch movement
when the pixel tolerance would allow it. The exact result remains visible.

| Exit | Meaning |
| --- | --- |
| 0 | Pixel tolerance and all region checks passed. |
| 1 | A threshold or region failed. Review the saved report. |
| 2 | Check the arguments. |
| 5 | Check input files, evidence compatibility and output paths. |

Keep the same build, scene, content and capture settings for a comparison.
Incompatible evidence cannot establish a match. Start a separate baseline
when changing those inputs. Use new output files and report directories
for every command.

## Accept an intentional change

After reviewing the turn, record a reason. The new baseline keeps the
previous digest and increments the revision. The original remains intact.

```sh
build/ichor visual replace reference.json turn.json accepted.json --reason "Use the upper route"
build/ichor visual compare accepted.json turn.json matches
```
