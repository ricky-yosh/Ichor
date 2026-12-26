# Editable project sources

The local project service owns source versions, placement changes, history
and receipts. Use the regular CLI or JSON-RPC under a full project grant.
Delegated scene tasks and occurrence-only readers have no source access.
[Source contracts](../../docs/architecture/tooling/authoring/README.md)
describe the broader acceptance cases.

## Create and review an edit

Use an empty disposable project for this example. Set `ENDPOINT` to the
private grant file of an authorized editor. Keep it out of shared output.
The default development project is `p-demo`. Read your actual project ID,
scene, revision, catalog and content generation first.

```sh
ichor --endpoint "$ENDPOINT" --json session.snapshot '{"project_id":"p-demo","scene_id":"scene-main"}'
ichor --endpoint "$ENDPOINT" help author.source.plan
ichor --endpoint "$ENDPOINT" --json author.source.apply - <<'JSON'
{
  "project_id": "p-demo", "scene_id": "scene-main",
  "expected_revision": 0, "content_generation": "cg-1", "catalog": "cat-1",
  "asset_id": "rail", "source_revision": 0, "schema": 1, "scope": "shared",
  "idempotency_key": "create-rail",
  "commands": [
    {"op":"source.create","name":"Rail","kind":"material","placements":["root"],
     "license":"CC0","notice":"Example author"}
  ]
}
JSON
ichor --endpoint "$ENDPOINT" --json author.source.inspect '{"project_id":"p-demo","asset_id":"rail"}'
ichor --endpoint "$ENDPOINT" --json author.source.plan - <<'JSON'
{
  "project_id": "p-demo", "scene_id": "scene-main",
  "expected_revision": 1, "content_generation": "cg-1", "catalog": "cat-1",
  "asset_id": "rail", "source_revision": 1, "schema": 1, "scope": "shared",
  "commands": [{"op":"source.rename","name":"Port"}]
}
JSON
```

The initial `source_revision` is zero for a new ID. On save it advances to
the new project revision. Later scene edits can move the project ahead.
Inspection's `created_revision` stays fixed throughout that source's
lifetime. Discard saved element selections if an asset ID has since
been recreated or forked into a new identity.
`author.source.list` accepts `project_id` and `expected_revision` with
optional `offset` and `limit` (1–128). Restart the listing at a new revision
if the project changes.

Compare the plan's normalized commands, affected paths, placements,
source digest and encoded size. Dropping this local draft cancels it.
Submit the **original request** to `author.source.apply` with a fresh
`idempotency_key` and the reviewed `digest`. Direct editors can also
commit a fully validated edit without a prior plan. Reinspect and review
stale drafts before submitting a new intent. A plan for one writer cannot
authorize another writer's edit.

Use `scope: "shared"` to edit the existing asset. To edit one placement,
set `scope: "fork"` and start the batch with
`{"op":"source.fork","asset_id":"new-rail","object_id":"root"}`.
The outer asset ID and source revision identify the original. Local
element IDs belong to the new asset after the fork. The placement
rebinds in the same transaction. A placement-only change can use the
[existing scene operations](../../docs/architecture/tooling/agent-authoring.md)
with a published product.

Supply a material texture link and its `source.dependencies` pins in
the same batch. Each entry has `asset_id`, `source_revision` and
`digest`. An editable input uses its source revision and digest from
`author.source.inspect`. For an import use its record revision and
`source_hash` from `asset.inspect`. Missing, replaced and revoked
inputs block publication until an authorized editor resolves the issue.

## Outcomes and recovery

On reply loss, reopen the service under the same project lock and query
`transaction.get` with the original writer, project ID, scene ID and
idempotency key. A client retaining the original request digest can
also supply `request_digest` to require an exact payload match. Reuse
the exact operation and payload only. A source
receipt remains recoverable for 512 project revisions. An expired key
returns `outcome.unknown` and remains reserved. The event and inverse
window is 256 revisions. For `author.source.undo` and `author.source.redo`
send current pins, the affected asset ID, the original scope, the original
`transaction_id` and a new key, omitting commands and digest. For Redo of
a removed asset set `source_revision` to zero. Reversal appends a project
revision and leaves the published generation and running world alone.

For large input, finish the private block upload before planning. Submit
`source.block` with the zero-based `index` and the writer's `token`.
Use stdin for the request. A plan shows the block digest and byte size.
It never echoes the token. Up to 64 ordered commands and 64 block
references fit one source gesture. The JSON source data limit is 4 MiB.
The combined source and inverse history budget is 32 MiB within the
[project database](../../storage/README.md).

Blocks preserve private upstream data. To copy a straight RGBA swatch
into a material, put `{"op":"material.sample","index":1,"offset":0}`
after the relevant `source.block` command. It reads four bytes at the
specified byte offset. Later block replacements need an explicit
sample to change the color. The package includes the selected color
and source provenance. The original blocks stay in private storage.

`author.source.inspect` reports an empty `issue` on success and inlines
source data up to 128 KiB. Read larger
documents with `author.source.read` using project ID, asset ID, source
revision, byte offset and length (1–131072). Supplying `index` reads the
corresponding immutable block. Concatenate decoded hex pages in order.
For a missing or corrupt block, an editor with build permission can
call `author.source.repair` with the source identity, revision and index
of a current or retained inverse. Repair verifies the private backup.
It never replaces a newer source revision. Back up the closed database
together with its sibling `.blocks` directory. Stop the service first.
Preserve private permissions and include the backup and history blocks.
Restore to a fresh path, issue new grants and verify reads and receipts
before editing. [The cold-copy test](../../integration/author_recovery_tests.blood)
checks both Undo and Redo with the original offline.

At capacity, reclamation must wait until neither the current root nor a
retained inverse nor any finished staging token needs the content.
[The quota test](blocks_tests.blood) releases two tokens independently.
A caller holding already-read bytes can finish after reclamation.

## Domain edits

Keep the project grant and revision rules above. Read the current catalog
before sending an operation. These examples use real CLI and socket clients.

- [Mesh](../mesh/README.md) retains element IDs during a shared edit or fork.
  Compare [both rowboats](../../integration/mesh_tests.blood) after reversal.
- [Terrain](../../integration/terrain_tests.blood) creates the tiled grid and
  applies a world-space brush. Inspect the returned changed sample ranges.
  Rebuild the affected neighbors before switching the published terrain.
- [Sprites](../../integration/sprite_tests.blood) keep layer, frame and
  palette identity in the editable source. Publish the sheet and timing
  together. Inspect the selected generation before playback.
- [Texture paint](../../integration/texture_tests.blood) reads the pinned
  placement with `author.source.surface`. Submit the stroke to the service,
  which resolves visibility and UV coverage. The [painted material](../content/texture.blood)
  references the color, normal and packed maps as a set.
- [Cinematics](../../integration/cinema_tests.blood) pin animation and
  audio dependencies in the same edit as their placement. Use
  `cinema.sample` to check the published sequence at a pinned tick.
  This read never starts or advances play. For a running authored game,
  use [run.adopt_cinema](../../integration/cinema_adoption_tests.blood)
  at a paused barrier with the observed run preconditions, a fresh retry
  key and the current published `cinema_generation`. A changed scene
  needs a reload. The call changes the next trigger and observation.
  The active shot retains its camera, animation and audio generation
  while authorized. [Replay](../live/replay.blood) follows the recorded
  switches. Read the new observation before playing again.

## Publish

Run `project.stage` on the trusted project with the current scene and
content revisions and the scene's approved license and notice. The
source keeps its own attribution. Include the returned roots in the
package. Prepare and publish with `content.prepare` and `content.publish`.
If a source changed in the meantime, restage and recook. Inspect
`asset.inspect` for the source revision and digest in the generated
origin. The published product's provenance binds that origin. A running
world keeps its launch generation until an explicit reopen. The
cinema-only switch above leaves game code, collision and the gameplay
sound bank on the original build.
