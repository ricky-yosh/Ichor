# Run a local Ichor project

These steps exercise the shared backend on a development machine. See the
[implementation ledger](../PROGRESS/work.md) for tested configurations.

## Build

[Download and verify a prebuilt application](../tools/ci/README.md#download-a-verified-build)
to skip compiling Ichor. In the commands below, use the extracted `Ichor-CLI/`
in place of `build/` for the three headless tools. On macOS open the extracted apps
from Finder. Compiling game source still needs the Blood toolchain.

For a source build on Apple silicon, follow the steps below. On Linux x86-64,
use `sh tools/build.sh release` in place of the desktop command.
[Linux Rune builds have a separate diagnostic and are not distributed](../tools/ci/README.md#linux-desktop-blocker).

Install [Blood 0.0.26](research/blood-setup.md) and put `blood` on your
path. Run these commands from the workspace root. The lockfile pins the
official packages to the release source commit and content hashes.

```sh
blood --version
blood pkg fetch
sh tools/build.sh desktop
```

This builds the service, command client, local installer,
[Rune editor](../editor/README.md) and Rune player together under `build/`.
On macOS the desktop build also creates `build/Ichor.app` and
`build/Ichor Player.app`. The editor's optional
[on-device dictation helper](../tools/speech/README.md) requires macOS 15
or later and Xcode Command Line Tools. Typing needs no microphone. Use
`sh tools/build.sh release` to build the three headless tools only.

## Work from Finder

Open **Ichor** in `build` or run `open build/Ichor.app`. Choose
**Create from template**, then **Choose parent folder…**. Edit the
suggested `My Project` name, or type the full path to a new folder.
Choose **Review**, check the folder and template, then
**Create project**. Confirm the local writer and session.

Open **Build and play** to activate a build and start a private run.
When ready, open **Package project**. Review the scene license and
notice, publish the content, activate a release build and publish the
package. Choose **Copy release SHA-256**. Keep this hash for future launches.

Open **Ichor Player** or run `open "build/Ichor Player.app"`.
Choose **Install a new game** and paste the hash into **Trusted SHA-256**.
In **Ichor**, choose **Show export in Finder**. With the export selected,
press Option-Command-C. Paste into **Exported game folder** in the player.
[Choose a parent folder](../player/README.md#install-with-finder) on the
startup disk and name your installation. Installation and running native code
require separate confirmation. The CLI supports [updating an existing
installation](../engine/delivery/README.md).

## Start a project

The launcher expects the tools to stay in the same directory. Choose an
empty or new folder. The project ID starts as the folder name. Moving the
closed project preserves that ID and its separate, randomly assigned
[project lineage](../engine/delivery/README.md#project-lineage). A backup
with the database keeps the lineage. Start an independent game with
`ichor new` and bring over its source and assets.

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
**Check this session** and confirm the prefilled fields. The editor and
CLI can work at the same time. Closing a window leaves the service running.

```sh
build/ichor open "$game"
```

`new` creates a Blood starter project and enables code access for that
session. Edit `src/game.blood` to change its fixed update. After closing,
`open` starts a fresh service with code and export disabled by default.
Only for a project whose code you trust, use
`build/ichor open "$game" --trust-code`. The compiler and game run with
your account's permissions. To change trust, close the existing service
first. Obtain a new endpoint after each restart.

For a tool that connects to the running service, `ichor status DIRECTORY
--json` returns the project ID, initial scene ID, trust status and endpoint.
`new` and `open` offer the same output with `--headless --json`. Keep
the endpoint local. It identifies the owner's grant file.

The starter uses a single Blood function. Use `--template 2d` or
`--template 3d` to [start with an empty scene](examples/new-game.md).
The [Actor example](examples/actors.md) reads health from the scene and
spends a charge on each shot. The [animation example](examples/animation.md)
plays a clip from a game event. For multiple systems, pick one of the
[editable scene games](examples/editable-games.md).

```sh
ridge="$HOME/Ichor Games/Signal Ridge"
build/ichor new "$ridge" --template shooter --headless
build/ichor build "$ridge"
build/ichor play "$ridge" --actions f.wwwddtf.
build/ichor close "$ridge"
```

The first shot hits cover. The second hits the sentry. For custom bindings,
pass comma-separated names such as `--action-names fire,idle` in place of
`--actions`. Check `game.actions` in `module.json` for overrides.

## Build and play

Keep the service from `new` running. The next commands compile the source,
activate that exact build and play in a private run. Your saved scene stays
unchanged.

```sh
build/ichor build "$game"
build/ichor play "$game" --actions ddwwdddd
build/ichor play "$game"
```

The starter starts at the origin. Move two spaces right, two up and four
right to reach the exit at `[6,-2,0]` on tick eight. In interactive play,
enter WASD to move, a period to wait or Q to quit. Press Return after
each sequence. Try moving the wall in `src/game.blood`, then rebuild.
Use `--player ID` to control an object with a Transform.
Use `build/ichor scenes "$game"` to list scene IDs. To play another scene,
add its ID to `roots` in `module.json`, rebuild, and pass `--scene ID` to
`play`. The scene needs a player object with a Transform. If you omit
`--player`, Ichor selects `root`.

The editor's **Build and play** panel uses the same project, source
revision and build. In **Assets**, publish changes before rebuilding.
Synchronous builds allow up to 120 seconds for compilation, plus tool
probes and publication. The client waits up to 170 seconds for `code.build`
or `job.execute`. Ordinary requests retain their 30-second deadline. On
`blood.timeout` or a compile error the last active build remains available.
Review the diagnostics before retrying.

If a compile or activation reply is lost, the launcher checks the exact
request once without resubmitting it. An unconfirmed operation stops the
workflow and prints its key and parameters. Use the same trusted grant and
those parameters with `code.build.receipt` or `code.restart.receipt`.
An old receipt describes that request only. Check `code.status` and
`source.inspect` for the current candidate, active build and source.
Restarting requires the matching revision, content generation and build.

## Save and verify a run

For a scene game, add `--record NAME` to keep an action log in the
project after the private run closes. For example, in the Signal Ridge
project above, reopen it with code access only if you trust the source.

```sh
build/ichor open "$ridge" --headless --trust-code
build/ichor play "$ridge" --actions f.wwwddtf. --record "Upper deck"
build/ichor recordings "$ridge"
```

Copy the 64-character recording ID into `recording`.

```sh
recording='replace with the recording ID'
build/ichor replay "$ridge" --id "$recording" --tick 10
build/ichor close "$ridge"
```

Verification runs the game again and checks the input, world and events at
each tick. Tick ten should show `hit`, `damage` and `victory`. It requires
the original service binary, exact active game build and access to the
recorded content. The [recordings guide](examples/recordings.md) explains
the 1,024-tick limit, private scope and deletion. Use a game save to
resume progress in an installation.

To check the rendered result, add `--capture frames.json` to a short
play command. [Compare frames and object masks](examples/visual.md)
offline and save a reviewed baseline.

## Refresh local assets

Import an asset in **Assets** or [with the CLI](examples/import.md).
Choose its asset ID and relative
path, review the license and attribution, and publish. To approve local
file updates, close the project and name those same files when reopening.
For example, a texture with ID `paint` and project path `paint.ppm` can
be updated from a file in a directory you control.

```sh
build/ichor close "$game"
art=$(cd "$HOME/Ichor Art" && pwd -P)
build/ichor open "$game" --headless --asset-root "$art" --asset-file paint=paint.ppm
build/ichor rescan "$game"
```

Use one `--asset-file ID=PATH` per selected source. The service keeps
the approved files and directories open for this session. It rechecks
the owner, path, type and rights, then publishes the changed set together.
Use a physical directory and regular files without links or hidden paths.
The selection supports up to 128 files, 128 directories including ancestors,
and 4 MiB of source bytes in total. Import generated sources explicitly.
If an editor replaces a file on save, review the replacement and reopen
the project with the same selection before rescanning.

## Package and install locally

Select a license and notice you have authority to grant for the authored
scenes. Set `SCENE_LICENSE` and `SCENE_NOTICE` in your shell first. The
package step publishes the scenes and linked content and activates a
release build. Check the source and imported material before proceeding.

```sh
build/ichor package "$game" --license "${SCENE_LICENSE:?Set a scene license}" \
    --notice "${SCENE_NOTICE:?Set a scene notice}"
```

Copy the 64-character value from the builder's `Package` line into
`digest`. Use a separate folder for the installed game. Accept only a
digest from a builder you trust. The game runs as your operating system
user and the digest alone cannot establish that code is safe.

```sh
digest='replace with the Package value'
installed="$HOME/Ichor Games/Installed Lantern"
package="$game/.ichor/exports/$digest"
build/ichor-install verify "$package" "$digest"
build/ichor-install install "$installed" "$package" "$digest"
build/ichor close "$game"
build/ichor-player "$installed" "$digest"
```

The player needs the installed files and trusted hash. It does not need
an editor, a running project service or the source tree. Use the arrows or
WASD and choose **Save** to keep progress. The window rejects a save if
another player has advanced the same installation. Audio starts muted.
For a scene game, try **Change keys** and **Run continuously**. The
[player controls](../player/README.md#controls-and-sound) explain
pausing, missed ticks and how to return to manual stepping.

To play in a terminal instead, run `build/ichor-install play "$installed"
"$digest"`. Terminal play saves each successful batch. Add
`--actions '[1,1,-3,0]'` for JSON output including the frame and image.
Use `build/ichor-install status "$installed"` to inspect the active release.

## Reopen a project

**Before upgrading**, close the service and back up the whole project.
Opening an older database assigns a [project lineage](../engine/delivery/README.md#project-lineage)
and upgrades it to format 2. An older service cannot open that format.
Recreate any [name-only layouts and scene pins](../editor/README.md)
and [default workspace preset](architecture/presentation/presets/inspection.md).
The old personal files are left in place.

```sh
build/ichor open "$game" --headless
build/ichor status "$game"
build/ichor close "$game"
```

Keep the project folder together. The private `.ichor` directory includes
the scene database. The `.ichor-game` directory contains source snapshots,
the build journal and local binaries. Back up the whole project while the
service is closed. Keep local session locators, grant files and generated
builds out of source control.

Use matching editor and service builds. Undo preserves the original actor
order, including scenes with custom IDs. An old deletion may lack both
an allocation slot and a recorded position. If several sibling positions
are possible, undo returns `conflict.undo` and leaves the scene unchanged.
Use a pre-deletion backup to recover that order.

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

When recovering a direct scene edit, include the optional `request_digest`
in `transaction.get`. Compute it with `ichor.scene.request_digest` from the
original method and submitted parameters before sending the edit. For
`preview.accept`, the service binds the reviewed edit and trial ID. The
acceptance message alone cannot reproduce that digest. A
different request under the same key returns `outcome.unknown`. Keep the
local draft until you can confirm which version committed. A receipt
lookup never submits an edit. A task correction or expiry stops new work
under the old binding. The same authorized writer can still recover an
exact committed result. Revocation withdraws that access, including
after a service restart.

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
database from the other build mode. The [source debugger](../tests/source_debug/README.md)
can launch a frame of an explicitly trusted development build under LLDB.
Its stack, breakpoint and step reports distinguish unavailable locals.
Use `debug.step` to advance the simulation clock independently.

### Bind a precommit fault

Use only a fresh disposable server. Under its Debug grant, read
`debug.fault.inspect {}` for the server's `run_id` and `project_id`.
Plan one valid ordinary authoring request. For example, to interrupt
writer A's next reviewed batch with idempotency key `trial-3`, substitute
the returned identities in this `debug.fault.arm` payload.

```json
{"run_id":"<current run>","project_id":"<scratch project>","operation":"author.batch.apply","writer":"a","attempt":"trial-3","phase":"precommit"}
```

Use that exact key with the **ordinary** CLI. Only a successful prepare
can hit the intervention. The other eligible operation is
`author.source.apply`. Keep the returned reference in the private
test trace. Pass `{"reference":"<reference>"}` to `debug.fault.inspect`
or `debug.fault.cancel`. Check the outcome, both monotonic timestamps,
supplied operation and writer. Require unchanged project state on refusal
and a successful unarmed control.

The development owner allows one outstanding intervention, valid for
60 seconds. Repeating the setup returns its current outcome, including
after cancellation, expiry or consumption. The owner retains at most
64 records and refuses more before evicting a retry guard. Stop the
server and discard the scratch target at teardown. Restart changes
the run identity. [Release rejection](architecture/tooling/session-design.md#release-rejection)
also requires testing the distributed backend on each applicable target.

## Check changes

Run the [process tests](../integration/README.md) after a development
build. They create temporary projects and need permission to bind local
sockets.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood test engine/scene --engine native --timeout 180
blood test integration/ipc_tests.blood integration/presets_tests.blood --engine native --timeout 600
blood test integration/export_scene_tests.blood integration/export_release_tests.blood --engine native --timeout 600
```

Run `blood test integration/ --tag timed --engine native --timeout 600`
separately for the delayed build and real compiler timeout checks. Allow
about three minutes.

Use the [verification design](architecture/tooling/verification-design.md)
to select additional model, replay and integration checks for each change.
