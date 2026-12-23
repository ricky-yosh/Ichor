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
blood check
sh tools/build.sh release
```

This builds the service, command client and local installer under `build/`.
For the native Rune editor, also build the
[editor entry point](../editor/README.md).

```sh
blood build --release ichoreditor.main -o build/ichor-editor
```

## Edit and reopen a project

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
