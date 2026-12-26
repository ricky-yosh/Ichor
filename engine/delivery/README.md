# Local package delivery

The exporter packages a pinned Blood game for the local development host.
Both development and release compiler configurations use that host's target.

| Development host | Target | Package format |
| --- | --- | --- |
| macOS arm64 | `macos-arm64-dev` | `ichor.mac.local.1` |
| Linux x86-64 | `linux-x86_64-dev` | `ichor.linux.local.1` |

Cook content and build the game on the destination platform. A package for
another host fails verification, installation and launch. Existing Mac
publications retain their original hashes. Linux support here covers local
headless packaging and the terminal installer. Linux runtime qualification
remains manual QA. Finder installation and desktop audio use macOS only.

The installer trusts a SHA-256 digest supplied independently by the authorized
builder. It does not sign packages or contact an update service.

## Publish

The server operator chooses the trusted source and export roots. Clients
cannot supply a compiler command, executable path or destination.

1. Build and restart the game against a published content generation.
2. Call `export.prepare` with `project_id`, `revision`, `content_generation`,
   `project_snapshot` from content, `build_digest`, `roots`, `current_only`
   and a fresh `idempotency_key`. Include the descriptor's runtime roots,
   seeded lookups and fallback choices. An object reference must resolve to
   a product of the declared kind. The bundle contains the transitive closure.
3. Call `export.publish` with the resulting `job_id`, or `job.cancel` with
   that ID and its own key. A current-only job checks the source, scene
   and content again. A historical job preserves its original bytes and
   reports them as stale if the project changes. Both require current rights.
4. Recover a lost reply with `export.get` and the job ID. A successful
   job returns `package_hash` and the manifest. Only the job commits a
   publication. Ignore unreferenced objects and staging directories.
   The package directory is `EXPORT_ROOT/PACKAGE_HASH`.

The manifest covers the generated runtime bridge, module descriptor,
executable, scenes, content recipes and product hashes, notices and toolchain.
SHA-256 covers the exact manifest bytes. The exporter adds no local paths,
timestamps, preview choices or job IDs to that manifest. It hashes the
compiler output and content verbatim.
The manifest hash covers `requirements` for the build target, game
bridge and content decoders in the selected closure. Interactive games
need software offscreen rendering. Linked player cues may use the macOS
audio helper, with an explicit silent fallback. Older manifests omit
`requirements` and derive the same minimum from verified package data.
The verifier preserves their exact bytes and hashes.
The package contains `game`, `manifest.json`, `content.json`, `scenes.json`
and `NOTICE.txt`. Symbols stay in the source workspace.

## Install and update

The Finder flow in [Ichor Player](../../player/README.md) is for new
installations. Choose a new folder inside a directory you own on the Mac’s
startup disk. Use absolute paths without links. The player checks the trusted
digest, prepares a private install and publishes it only if the destination
is still absent. It leaves the game stopped for a separate review.
If `install.uncertain` appears, check the published folder in Finder before
opening it with the original hash. Use the CLI below to update or roll back.

Build the local utility in the repository. Use a private, dedicated directory
for each game's installation. Use the package hash from the trusted job.

```sh
blood build --release ichorcmd.install.main -o ichor-install
./ichor-install verify "$package_a" "$hash_a"
./ichor-install install "$home" "$package_a" "$hash_a"
./ichor-install status "$home"
./ichor-install install "$home" "$package_b" "$hash_b" mapping.json
./ichor-install rollback "$home" "$hash_b"
./ichor-install install "$home" "$package_b" "$hash_b"
./ichor-install uninstall "$home" "$hash_b"
```

The status includes the verified release directory and save identity.
Installation and verification leave the game stopped. Both launchers run
the installed game as native code with the player's OS permissions. Use a trusted
builder and its independently obtained hash.
A matching digest checks integrity. It cannot establish trust in the author.

## Play an installed game

See the [player guide](../../player/README.md) for installation, controls,
save recovery and troubleshooting.

### Desktop window on macOS

Build the Rune player once on the development machine.

```sh
blood build --release ichorplayer.main -o build/ichor-player
```

Copy `ichor-player` to the player machine. The executable uses the selected
installation directly. No editor, project source, server, grant or Blood
toolchain is required on that machine.

```sh
./ichor-player "$home" "$hash_a"
./ichor-player "$home" "$hash_a" --scene scene-main --player root
```

Move with the arrow keys, WASD or the on-screen buttons. Press period to wait
one tick. In the starter, move up twice and right six times to reach the
green exit. The window displays the rendered scene and current game tick.

Select **Save** or press Command-S or Control-S to keep your progress.
Moves stay in memory until you save. Escape, **Quit** and the window close
button offer **Save and quit**, **Keep playing** and **Quit without saving**
if you have unsaved moves. The player checks the active release and previous
save before writing. Reopen the game if another window changes either one.

Sound starts muted. Include the linked scene products `binding.music`,
`binding.move` or `binding.victory` in the package roots to enable **Sound on**.
Scene games can link other event names using `binding.EVENT`.
The macOS player plays the music once when enabled, or movement cues when
there is no music. Reaching the starter exit can trigger a victory cue.
Playback uses the system audio player and a private temporary WAV file.
Use **Mute** to stop playback. Device output requires manual testing.

### Terminal

Copy `ichor-install` to the player machine with the release. Once installed,
the game needs neither Blood nor the project directory. The launcher checks
the active package, its manifest and all listed files before every batch.

```sh
./ichor-install play "$home" "$hash_a"
./ichor-install play "$home" "$hash_a" --scene scene-main --player root --actions '[1,1,-3,0]'
```

Move with WASD, wait with `.`, or quit with `q`. Press Enter after each
sequence. The starter shows the player as `@` and the exit as `*`. Try
`wwdddddd` to move above the wall and reach the exit. Other projects run
their own compiled movement code. Choose a scene and object by persistent
ID. Without flags, the launcher uses the first playable scene and its `player`
object if present, otherwise `root`. The object needs a Transform.

Each successful sequence saves the latest frame for this scene and player.
Reopen with the same command to resume. An update carries this progress with
the compatible save. Rollback uses the previous release's own progress.
A second session must reopen if another writer changes the save.

`--actions` accepts a JSON array of 1–1024 integers. The starter maps
left to `-1`, right to `1`, up to `-3`, down to `3`, and wait to `0`.
The result includes every tick's frame, the final frame, the authored
position plus game displacement, the new save hash, and a 400 × 240 PPM
image in `ppm_base64`. Rebuild and reinstall older single-frame games to
use this mode.

### Scene games

An API 2 descriptor pins the scene bridge, selected physics adapter,
dimension and game state schema. Include at least one authored scene ID
among the descriptor roots. Each numeric input advances one fixed tick
through the registered systems. The host checks proposed changes, runs
queries against the final layout and makes their results available to the
next tick. Rendering uses the pinned scene and product closure.

```sh
./ichor-install play "$home" "$hash_a" --actions '[1,1,0]'
```

The default inputs add left and right turn (`-2`, `2`), fire (`4`),
interact (`5`), dash (`6`), restart (`7`), jump (`8`) and aim (`9`).
The JSON response includes the full final `game` state. `frame` and
`frames` report rounded displacement from the authored actor's position
on XY in 2D and XZ in 3D. Save and resume use precise actor coordinates.
The window and terminal show the game's own HUD and use the same controls.
The terminal lists action codes and shortcuts from the verified game.
Type `:bind 1 k` on its own line to move action 1 to K for this session.
The previous holder of K loses its shortcut. Type `:clear 1` to remove the
key or `:action 1` to play the action once, even without a key. Choose a
letter other than Q, a digit or a period. Rebinding never advances the game.
Q quits and the next session starts with the original controls.

Scene batches have a shared five-second tick budget. A child already in
flight has its own five-second timeout. Late results or a rejected tick
discard the batch before it can change the save.

The installer, status and batch play commands include `negotiation` with
required, selected and missing capabilities and optional fallbacks. The
installer checks the desktop helper. Terminal play selects silent output
even on a Mac with the helper installed. A missing requirement fails with
`install.capability` before activation or game execution. Status stays
readable for recovery. Export checks the headless path before publication
and reports missing requirements through `export.build`. No hardware
qualification follows from these software checks.

## Save compatibility

The descriptor version is the save version. A patch at the same version
rechecks every saved reference and preserves the save bytes. A newer version
needs a forward migration. Every collected key or route must map once. A sample
`mapping.json` for the native fixture follows.

```json
{
  "from_version": 1,
  "to_version": 2,
  "mappings": [
    {
      "before": {"id": "key", "asset_id": "rare-room"},
      "after": {"id": "vault-key", "asset_id": "rare-room"}
    },
    {
      "before": {"id": "route", "asset_id": "arena-fallback"},
      "after": {"id": "upper-route", "asset_id": "arena-fallback"}
    }
  ]
}
```

### Project lineage

The backend records a random `project_lineage` in the project database at
creation or first open of an older project. Back up before opening an older
database. The format 2 upgrade is atomic and older servers refuse it.
Owner `session.info` reports the identity. Moves and database copies keep it.
Treat copies as the **same game**. Either copy can update compatible saves.
For an independent fork, create a [new project](../../docs/getting-started.md#start-a-project)
and transfer source and assets without the database. The manifest, installation and save must agree
before an upgrade or checkpoint can reuse progress. This check supplements
the trusted package hash and the compatibility checks below.

Older installations without lineage can resume or reinstall their exact
releases. They cannot establish a match to an unknown release. Use a separate
installation folder for that release and keep the original to play its saves.

An API 2 save keeps the validated `game` state under each scene/player
run. Older frame-only saves omit that field. An update requires the same
game API, state schema, dimension, fixed tick rate and physics adapter.
The unlock mapping above only changes persistent unlock references.
The game keeps its own progress, actor settings and pending queries.
Updating a saved scene requires the same actor IDs, hierarchy and prototype
assets. For meshes this includes the linked surface object and its asset.
You can recook an asset under the same ID and kind. A replacement ID or
missing scene asset for an unlock causes `save.content`. Its `input` names
the asset to check. Keep playing the current release until a compatible
update or corrected unlock mapping is available.

An incompatible application or state format fails with `save.incompatible`
and leaves the previous installation and save selected. Choose a different
installation folder to start the new game separately.

The game records progress with `save_progress` and the identity returned by
`installed`. A local game process can also submit a save file with
`./ichor-install checkpoint "$home" "$hash_a" "$save_hash" progress.json`.
The save must name the same project and version. Every unlock must resolve
to an object in the packaged scene. A local player can spend a saved unlock with
`./ichor-install use "$home" "$hash_b" "$save_hash" vault-key`. Both hashes
must still match. Save hashes and releases live under separate directories.
A single atomic replacement of `installed.json` selects both. If updating
fails, reopen the previous release and correct the missing or ambiguous
mapping before retrying. Rollback reopens A's compatible save. Retrying B
restores B's latest progress. The two branches stay separate. Uninstall
removes known releases and retains saves for reinstall.

Run `blood test --engine native engine/delivery --timeout 300` for the
native package and recovery tests. These cover the local profile only.

## Reproduce delivery checks

Run these from the repository with Blood 0.0.23 and its locked test-only
`pkg/verify` dependency.

```sh
blood --json test --engine native engine/delivery --timeout 300
sh tools/build.sh
BLOOD_NO_VERDICT_CACHE=1 blood test integration/export_scene_tests.blood integration/export_release_tests.blood --engine native --timeout 600
```

The publication model starts with one running job in either current-only
or historical mode. One edit and one rights revocation can precede cancellation
or publication. Both terminal operations permit retries. The update model
starts with A and one unused key. It permits a pending B installation, a
concurrent spend, activation or cancellation, rollback, and repeated spends
and updates. Each graph checks for deadlocks and must exhaust its finite
state space. The tests replay each shortest prefix plus every outgoing
action on a fresh native store. A mismatch reports the action sequence
and first divergent step. These checks cover serial orderings at the API
boundary. The process check separately restarts the server after publication,
then moves the source directory away and exercises the installed games.
