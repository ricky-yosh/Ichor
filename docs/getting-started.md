# Run a local Ichor project

These steps exercise the shared backend on a development machine. See the
[implementation ledger](../PROGRESS/work.md) for tested configurations.

## Build

Install [Blood 0.0.19](research/blood-setup.md) and put `blood` on your
path. Run these commands from the workspace root. The lockfile pins the
official packages to the release source commit and content hashes.

```sh
blood --version
blood pkg fetch
sh tools/build.sh desktop
```

This builds the service, command client, local installer and
[Rune editor](../editor/README.md) together under `build/`. Use
`sh tools/build.sh release` to build the three headless tools only.

## Start a project

The launcher expects the tools to stay in the same directory. Choose an
empty or new folder. The project ID starts as the folder name. Moving the
closed project later preserves that ID.

```sh
game="$HOME/Ichor Games/Lantern"
build/ichor new "$game" --headless
build/ichor status "$game"
endpoint=$(build/ichor status "$game" | sed -n 's/^Endpoint //p')
build/ichor --endpoint "$endpoint" help
build/ichor --endpoint "$endpoint" --json session.info '{}'
build/ichor --endpoint "$endpoint" --json session.snapshot \
  '{"project_id":"Lantern","scene_id":"scene-main"}'
```

Omit `--headless` on `new` or `open` to launch the editor. Choose
**Connect to a session** and confirm the prefilled fields. The editor and
CLI can work at the same time. Closing a window leaves the service running.

```sh
build/ichor open "$game"
build/ichor close "$game"
build/ichor open "$game" --headless
build/ichor close "$game"
```

`new` creates a Blood starter project and enables code access for that
session. Edit `src/game.blood` to change its fixed update. After closing,
`open` starts a fresh service with code and export disabled by default.
Only for a project whose code you trust, use
`build/ichor open "$game" --trust-code`. The compiler and game run with
your account's permissions. To change trust, close the existing service
first. Obtain a new endpoint after each restart.

Keep the project folder together. The private `.ichor` directory includes
the scene database. The `.ichor-game` directory contains source snapshots,
the build journal and local binaries. Back up the whole project while the
service is closed. Keep local session locators, grant files and generated
builds out of source control.

## Work with separate writers

Choose a private directory for the project. Use a physical path without
symlink components. The example creates the database in a temporary
directory. For long-lived work choose a persistent directory you own.
Keep the session path short enough for a local Unix socket.

```sh
work=$(mktemp -d /tmp/ichor.XXXXXXXX)
work=$(cd "$work" && pwd -P)
build/ichord --session "$work/first" --project "$work/project.db" &
pid=$!
```

Wait for `ready` before connecting. The service creates a new session
directory and issues a separate grant for each configured writer.
Protect the entire directory. A process that can read another writer's
grant can use that writer's capabilities. Give a delegated tool access
only to its own grant and the socket. Do not copy grant contents into
prompts, commands, diagnostics or source control.

Use two writers to inspect the same project. The initial scene has a
single root. This example records one edit under a stable retry key.

```sh
build/ichor --endpoint "$work/first/a.grant" discover edit.apply
build/ichor --endpoint "$work/first/a.grant" --json edit.apply - <<'JSON'
{
  "target": "project",
  "project_id": "p-demo",
  "scene_id": "scene-main",
  "expected_revision": 0,
  "content_generation": "cg-1",
  "idempotency_key": "first-rename",
  "commands": [
    {"op": "entity.rename", "object": {"object_id": "root"}, "name": "Door"}
  ]
}
JSON
build/ichor --endpoint "$work/first/b.grant" --json session.snapshot \
  '{"project_id":"p-demo","scene_id":"scene-main"}'
```

The second writer should see `Door` at revision 1. To use the editor,
connect while this session is running.

```sh
build/ichor-editor --endpoint "$work/first/a.grant" --project p-demo --scene scene-main
```

Stop the service using its owner grant. Reopen the same database with a
fresh session directory and recover the original receipt as writer `a`.

```sh
build/ichor --endpoint "$work/first/owner.grant" --json server.stop '{}'
wait "$pid"
build/ichord --session "$work/second" --project "$work/project.db" &
pid=$!
```

After the next `ready`, run the following commands.

```sh
build/ichor --endpoint "$work/second/a.grant" --json transaction.get \
  '{"project_id":"p-demo","scene_id":"scene-main","idempotency_key":"first-rename"}'
build/ichor --endpoint "$work/second/owner.grant" --json server.stop '{}'
wait "$pid"
```

The backend uses [Blood bsqlite](decisions-made/native-storage-and-ui.md).
Only one service may hold the project lock. Keep the database and lock
in the same private directory. During a write, allow space for the staged
copy. The current adapter limits the complete image to 128 MiB. If a reply
is lost, query the receipt or retry the identical command with the same
writer and key. After an abrupt stop use a new session directory.

## Inspect development behavior

Build the development tools explicitly. Use a separate disposable project.

```sh
sh tools/build.sh dev
build/ichord-dev --session "$work/debug" --project "$work/scratch.db" --disposable &
pid=$!
```

After `ready` inspect the commands available to the Debug CLI.

```sh
build/ichor-debug --endpoint "$work/debug/debug.grant" discover debug.step
build/ichor --endpoint "$work/debug/owner.grant" --json server.stop '{}'
wait "$pid"
```

Development commands require the development service and a Debug grant.
Use the ordinary client for project operations. The service rejects a
database from the other build mode.

## Check changes

Run the process tests after a development build. They create temporary
projects and need permission to bind local sockets.

```sh
blood test engine/scene --engine native --timeout 180
python3 tests/ipc/check.py -v
python3 tests/presets/check.py -v
python3 tests/export/check.py -v
```

Use the [verification design](architecture/tooling/verification-design.md)
to select additional model, replay and integration checks for each change.
