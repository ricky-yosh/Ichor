# Import a local asset

Use a running project that you own. File import works with project code
access disabled. The importer requires a license, a notice, and
`--distribute` to confirm distribution rights. Only use that flag when
you have those rights. The command sends the selected bytes and project
metadata to the local service. It does not upload files.

## Try a texture and a material

[Build Ichor](../getting-started.md#build) and run these commands from the
checkout. Choose two unused folders. The example uses a one-pixel PPM
and a material that refers to the texture by ID.

```sh
project="$HOME/Ichor Games/Palette"
art="$HOME/Palette Art"
mkdir "$art"
printf 'P3\n1 1\n255\n55 140 220\n' > "$art/sky.ppm"
printf '%s\n' '{"format":"material","version":2,"objects":[{"object_id":"surface","assets":[{"asset_id":"sky","kind":"texture"}]}]}' > "$art/wall.material"

build/ichor new "$project" --headless
build/ichor import "$project" --file "$art/sky.ppm" --id sky --kind texture \
  --license CC0 --notice "Palette example" --distribute
build/ichor import "$project" --file "$art/wall.material" --id wall --kind material \
  --license CC0 --notice "Palette example" --distribute --publish --json
```

The first command saves the source and prints its SHA-256 and content
revision. **Only `--publish` prepares and publishes all pending project
content.** You can also publish later in the editor's Assets panel.
Publication produces a local content generation. Use the editor to assign
an asset to a scene object.

## Choose a source

| Kind | File endings |
| --- | --- |
| `texture` | `.png`, `.ppm` (P3 or P6). Use `--flip-y` to reverse rows. |
| `mesh` | `.obj` |
| `animation` | `.animation`, `.animation.json` |
| `cue` | `.cue`, `.cue.json` |
| `material` | `.material`, `.material.json` |
| `scene` | `.scene`, `.scene.json` |

- `--file` accepts a physical absolute path or a path from your current
  directory. Choose a regular file you own without links, hidden folders,
  parent traversal or reserved names such as `credentials.ppm`.
- `--path tiles/sky.ppm` sets the logical project path. The default is
  the filename. Use ASCII letters, digits, underscores, hyphens and dots
  for the ID, filename and each path component. Avoid trailing dots.
- Keep the same ID and kind to update or move an asset. A copy needs
  a new ID and a distinct project path. Paths compare case-insensitively.
- The encoded JSON request must fit in 1 MiB. About 250 KiB of source
  bytes usually fit. Large files fail before the import request is sent.
- For generated files add `--generator NAME --version VERSION --input REF
  --settings TEXT`. Repeat `--input` for more references and supply
  `--seed N` when applicable. Ichor records the selected bytes' digest.
  These fields become project metadata. Keep private data out of them.

## Pin a generator input

Use an external label like `--input palette` for a reference that lives
outside the project. Ichor stores the label without contacting the tool.
For a project input, use `--input asset:ID@SHA256`. Copy the current
`source_hash` from the input's import result or `asset.inspect`. In the
Assets panel enter the same references separated by commas. Each entry
must be nonempty and unique.

For example, this command adopts a generated one-pixel image based on the
unchanged `sky.ppm` above. Replace the sample output and settings with
your own when recording a real generator run.

```sh
printf 'P3\n1 1\n255\n27 70 110\n' > "$art/dusk.ppm"
build/ichor import "$project" --file "$art/dusk.ppm" --id dusk --kind texture \
  --generator shade --version 1 --settings 'floor(channel / 2)' \
  --input asset:sky@a35d8b323ff1767369d5fc1fb4d660cf76b56fe5c3a3326457b2b42dc93c91be \
  --license CC0 --notice "Palette example" --distribute --publish
```

Ichor rejects missing or stale project inputs before adoption. It retains
the input's ID, kind, revision, digest and credits in `input_pins` on the
generated asset's inspection record. To inspect the original bytes later,
pass that input's ID and revision to `asset.inspect`. An import accepts up
to 128 project inputs and 64 KiB of input credits.

Changing or removing `sky` leaves the adopted `dusk` image intact. To use
a new input, generate a new file and explicitly import it with the updated
hash. A package containing only `dusk` carries the required credits and
provenance digest. The source bytes, input labels and generator settings
remain in the project. Revoking the input's distribution rights blocks
export of derived images, including earlier generations.

The `asset:` prefix is reserved. Older projects that used this prefix
before input pins were available can still inspect the saved source.
Review the inputs and import that source again before publishing it.
Rename any external label that starts with `asset:`.

## Check for changes

Pass `--expected-revision N` with the content revision you reviewed.
A stale revision stops the import. Review changes before submitting again.
With `--json`, the success record includes `source_hash`, `revision` and
`published`. A published result also gives `content_generation` and
`project_snapshot`. Inspect the source through `asset.inspect` or resolve
a published ID and kind at its exact generation through `content.resolve`.

If preparation fails after import, the source remains saved. A JSON
diagnostic on stderr includes `imported_revision` in that case. For
`scan.missing`, import the missing dependency and publish again. The last
successful generation remains available.

To rescan the example after editing the texture in place, explicitly
approve the file when reopening. A rescan publishes changes to approved
files. Reopen to approve a replacement after a save-by-rename. Generated
assets require another explicit import.

```sh
build/ichor close "$project"
build/ichor open "$project" --headless --asset-root "$art" --asset-file sky=sky.ppm
printf 'P3\n1 1\n255\n180 110 70\n' > "$art/sky.ppm"
build/ichor rescan "$project"
build/ichor close "$project"
```
