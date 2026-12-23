# Save and verify a private recording

A Scene v2 recording preserves the actions, per-tick hashes, starting scene
and build identities from a run. Save explicitly before closing. After a
rewind, saving captures the current branch. Closing by itself discards the
run. A recording verifies an earlier playthrough. Use a game save to
continue playing.

## Quick start

In a trusted [Lantern Vault project](editable-games.md#lantern-vault)
with its service running and a build active, record three moves right.
Use the recording ID shown by the list to inspect the pickup tick.

```sh
build/ichor play "$game" --actions ddd --record "Brass key"
build/ichor recordings "$game"
recording='replace with the recording ID'
build/ichor replay "$game" --id "$recording" --tick 3
```

## Record the key pickup through RPC

[Build Ichor](../getting-started.md#build) and choose a new folder. This
example starts [Lantern Vault](editable-games.md#lantern-vault) and uses
Python 3 to pass each confirmed observation back to the CLI.

```sh
game="$HOME/Ichor Games/RunArchive"
build/ichor new "$game" --template roguelike --headless
build/ichor build "$game"
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
python3 - "$endpoint" <<'PY'
import json, subprocess, sys, uuid

def call(method, **params):
    output = subprocess.check_output([
        "build/ichor", "--endpoint", sys.argv[1], "--json", method, json.dumps(params)
    ])
    return json.loads(output)["result"]

def command(state):
    return dict(target="run", world_id=state["world_id"],
                expected_revision=state["revision"],
                expected_observation=state["observation"],
                content_generation=state["content_generation"],
                idempotency_key=uuid.uuid4().hex)

session = call("session.info")
project = session["project_id"]
active = call("code.status", project_id=project)["active"]
start = call("run.start_authored", target="run", project_id=project,
             scene_id=session["scene_id"], object_id="root",
             expected_revision=session["revision"],
             session_incarnation=session["session_incarnation"],
             content_generation=session["content_generation"],
             build_digest=active["build_digest"], idempotency_key=uuid.uuid4().hex)
played = call("run.play", **command(start), actions=[1, 1, 1])
saved = call("run.record", **command(played), name="Brass key")
call("run.close", **command(played))
print(saved["recording_id"])
PY
```

## Reopen and verify

Only enable code access for a project you trust. Verification executes the
authored game with your account's permissions. After reopening, get a fresh
endpoint. Replace `RECORDING_ID` with the ID printed above or listed by
`run.recordings`. Names can repeat.

```sh
build/ichor close "$game"
build/ichor open "$game" --headless --trust-code
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
build/ichor --endpoint "$endpoint" --json run.recordings '{"project_id":"RunArchive"}'
build/ichor --endpoint "$endpoint" --json run.read_recording \
  '{"project_id":"RunArchive","recording_id":"RECORDING_ID"}'
build/ichor --endpoint "$endpoint" --json run.replay_recording \
  '{"project_id":"RunArchive","recording_id":"RECORDING_ID","event_tick":3}'
```

The recording's `sha256` identifies the action log and its original pins.
`recording_id` identifies this saved copy. Verification checks every tick
and returns `verified_ticks` and `final_digest`. Request `event_tick` to
include events from one verified tick. Here, `moment.events` includes
`pickup`. A changed engine returns `replay.incompatible`, a missing or
changed active game returns `build.stale`, and different tick results
return `replay.diverged` with the first mismatch.

Scene v2 ticks share a 25-second deadline per `run.play`, `run.replay` or
`run.replay_recording` request. Each game process gets at most 5 seconds.
If `run.play` returns `code.timeout`, the batch leaves the run unchanged.
Try fewer actions per request with a new idempotency key. Replay checks
the whole recording in one request, so a long recording can time out
even if each original batch succeeded.

## Privacy and removal

The trusted project's SQLite database keeps the recording. Exports omit it.
Access requires the original logical writer and profile with build access.
Private names and revision identifiers stay visible to their owner so the
owner can find and discard obsolete recordings. Reading the action log or
replaying it checks current rights to the pinned content.

A run can record through tick 1,024. The project holds up to 64 recordings
and 16 MiB of recording data. At `recording.limit`, explicitly discard a
recording by its ID to reclaim space. This removes the saved copy. It does
not change a running game or remove copies from backups.

```sh
build/ichor --endpoint "$endpoint" --json run.discard_recording \
  '{"project_id":"RunArchive","recording_id":"RECORDING_ID","idempotency_key":"remove-brass-key-1"}'
build/ichor close "$game"
```

Choose a fresh key for each save or discard. Retry a lost reply using
exactly the same parameters. Only hashes remain in the last 256 discard
receipts. Older retries can report a missing recording or expired outcome.
A retry cannot restore a discarded recording.
