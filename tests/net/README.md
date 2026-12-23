# Local co-op

Two authenticated clients share one character in the built-in `shooter` or
`roguelike` game. The owner invites one editor, controls the clock, attacks,
interacts and can brake. The editor steers. Each movement axis accepts
−1, 0 or 1. Missing movement is neutral. Send 1–12 frames per call at 60 Hz.
Use the next predicted tick for movement and the next confirmed tick for
host actions. After a dropped reply, inspect `net.snapshot` before resuming.

The owner uses `session.info` to pin the project revision and content
generation. Edits made during play apply on the next launch. The invitation
names a local grant such as `a` or `b`. Only its authenticated writer and
profile can accept. Share the network ID with the invited client and keep
each grant file private. Other editors, delegated agents and restricted
viewers cannot read the match.

## Play two ticks

Start a [local project](../../docs/getting-started.md) and run this example
from the repository root. The example drives both roles on the same machine
using the ordinary CLI and the existing private Unix socket.

```sh
game="$HOME/Ichor Games/Lantern"
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
python3 - "$endpoint" <<'PY'
import json, pathlib, subprocess, sys, uuid

directory = pathlib.Path(sys.argv[1]).parent

def call(role, method, **params):
    args = ["build/ichor", "--endpoint", directory / (role + ".grant"),
            "--json", method, json.dumps(params)]
    return json.loads(subprocess.check_output(args))["result"]

project = call("owner", "session.info")
offer = call("owner", "net.open", project_id=project["project_id"],
             expected_revision=project["revision"], session_incarnation=project["session_incarnation"],
             content_generation=project["content_generation"], player="a", genre="shooter",
             seed=101, idempotency_key=uuid.uuid4().hex)
room = {"network_id": offer["network_id"]}
try:
    invite = call("a", "net.snapshot", **room)
    call("a", "net.join", **room, manifest=invite["manifest"])
    call("a", "net.predict", **room, first_tick=1, frames=[dict(x=1, y=0)] * 2)
    result = call("owner", "net.step", **room, first_tick=1,
                  frames=[dict(attack=True, interact=False, brake=True)])
    print(result["last_report"])
    call("owner", "net.step", **room, first_tick=2, frames=[dict(attack=False, interact=False)])
    print(call("a", "net.replay", **room))
finally:
    call("owner", "net.close", **room)
PY
```

Braking corrects the first predicted step. The client replays its second
movement and receives the confirmed shot once. The latest report stays
visible on subsequent reads. Treat its audio events as observations.
`net.replay` verifies up to 32 recent host batches without sending audio.
The session holds one match in memory. Closing it or stopping the service
discards movement and replay data. Use a fresh key for the next match.

This profile uses the two reference games and the local service's grant
roster. Internet play, separate avatars, account providers and persistent
replay archives remain outside this mode. To run the targeted smoke test,
build the ordinary server and CLI and run
`blood test integration/net_tests.blood --engine native`.
