# Play a published song

Build the ordinary CLI and server with `sh tools/build.sh`. Run
`blood test 'ichorchecks.playback test_cold_ending' --engine native --timeout 600`
for a temporary project that saves a
two-note piece, cooks it, links it to a level and publishes the content.
The test restarts the server, compares the in-game ending with the audition
and replays the recording. Set `ICHOR_BIN_DIR` to use another build.

## Choose a game event

Use `audio.bind` to associate the cooked cue with an event, then call
`audio.link`, `content.prepare` and `content.publish`. The game uses the
exact published generation. A saved edit or an audition alone leaves the
published sound unchanged.

| Binding event | When it plays |
| --- | --- |
| `level.one.complete` | The player unlocks the door in the 2D roguelike. |
| `level.two.complete` | The player defeats the arena target in the 3D shooter. |
| `victory` | Either ending when that level has no specific theme. |
| `gate.opened` | The 2D door opens. This cue can overlap a published ending. |
| `player.step` | A foot lands on stone in 2D or metal in 3D. Takes precedence over `footstep`. |
| `footstep`, `damage`, `pickup`, `shot` | The named gameplay event fires. |

Unlinked events use the reference sounds. A missing generation, invalid
linked product or revoked right fails the run. The recording manifest
lists the selected bindings and their notices. Retain those notices when
sharing a mix.

## Save and listen to the mix

With a running project, set `ENDPOINT` to the owner's local endpoint and
`GENERATION` to the published content generation. This example uses the
initial scene revision of `p-demo`. Adjust the project and revision to
match your scene.

```sh
build/ichor --endpoint "$ENDPOINT" --json game.run - > run.json <<JSON
{"project_id":"p-demo","expected_revision":0,"content_generation":"$GENERATION",
 "genre":"roguelike","seed":101,"ticks":120,"audio":true,
 "inputs":[{"tick":1,"action":"right","pressed":true},
           {"tick":60,"action":"right","pressed":false},
           {"tick":60,"action":"interact","pressed":true}]}
JSON
python3 - <<'PY'
import base64, hashlib, json
with open("run.json") as stream:
    result = json.load(stream)["result"]
wav = base64.b64decode(result["wav_base64"], validate=True)
if result["recording"]["audio_hash"] != "sha256:" + hashlib.sha256(wav).hexdigest():
    raise SystemExit("WAV digest mismatch")
with open("ending.wav", "xb") as stream:
    stream.write(wav)
PY
```

Open `ending.wav` in a player. The mix is mono PCM16 at 48 kHz. Each
60 Hz tick covers 800 samples. A fresh run includes tick zero. The example
reaches the door at tick 60, one second into the WAV. Extend the run for
longer endings. A positive-length `game.resume` from a nonzero checkpoint
includes only the new ticks, continuing active voices. Pass `audio: true`
to `game.resume` or `game.replay` to retrieve those bytes as well.

For an existing game job, download its JSON artifact and use the bundle's
`audio.id` and `audio.hash` to save the exact mix directly.

```sh
build/ichor --endpoint "$ENDPOINT" --json artifact.get \
  "{\"artifact_id\":\"$AUDIO_ID\",\"expected_hash\":\"$AUDIO_HASH\"}" --out ending.wav
```
