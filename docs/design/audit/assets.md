# Assets and editable sources

[Source audit](README.md) · [Scene edits](start.md#change-a-transform) · [Audio](creators.md) · [Build and package](play.md)

## Import, publish and assign

[16](../../../PROGRESS/matrix.md#design-16) · [17](../../../PROGRESS/matrix.md#design-17) · [24](../../../PROGRESS/matrix.md#design-24) · [S06](../../../PROGRESS/matrix.md#design-s06)

1. **Assets** reads `content.pin`. [`Editor.local_files`](../../../editor/assets.blood)
   accepts a local file and checks the encoded 1 MiB request limit. The
   reviewed `asset.import` carries bytes, logical path, license, notice,
   distribution rights and any generator provenance. Keep the host path
   private. The panel offers PNG or PPM textures, OBJ meshes and JSON
   materials, scenes, cues and animations. `ichor import` ([`import_asset`](../../../cmd/launcher/import.blood))
   verifies the returned source and hash and can request publication.
2. [`handle_isolated`](../../../engine/content/worker.blood) delegates
   validation or cooking to a worker. The [service](../../../engine/content/operations.blood)
   retains authority. Import requires edit access. **Review build** uses
   `content.prepare`. Build access gates preparation, publication and
   cancellation. [`publish`](../../../engine/content/catalog.blood) rechecks
   writer, attempt, snapshot, previous generation and product closure.
   An import can succeed while publication fails. Reconcile a lost reply
   by writer and key with `content.receipt`.
3. **Assign** uses `Editor.assign` to draft a reference on the Inspector
   selection. [`Draft.asset`](../../../engine/scene/draft.blood) checks
   product ID, kind and generation. Replacement requires the same kind.
   Confirm the [reviewed scene edit](collaboration.md#one-project-writer)
   separately. The [published catalog](../../../backend/domains.blood)
   can advance while a live world retains its earlier pin.

**Still to exercise** · Compare [`import_assets test_import_and_publish`](../../../integration/import_assets_tests.blood)
and [the private path case](../../../editor/assets_tests.blood) with
[`content test_missing_dependency_is_historical_only`](../../../integration/content_tests.blood).
Trace a changed input through its dependants and an unrelated control.
Check [CONTENT-002](../../../PROGRESS/matrix.md#content-002) against current export
after revocation or a failed cook. There is no dedicated uses browser.
For placement, compare Escape, invalid drop, stale product and a fresh
retry. The current assignment buttons leave drag preview, placement and
selection after drop untested. Importing OBJ supplies no collision wizard.

## Five approved workflows still need editable sources

[Scope](../../decisions-made/asset-authoring.md) · [AUTHOR-001](../../../PROGRESS/matrix.md#author-001) · [AUTHOR-002](../../../PROGRESS/matrix.md#author-002)

The [authoring plan review](../../../PROGRESS/work.md#authoring-plan-review)
checked documentation. [Run evidence remains open](../../../PROGRESS/work.md#open-qualification).
Start with the [two-writer and restart cases](../../architecture/tooling/authoring/README.md#two-writers-and-a-restart).
The scene transaction and import receipt paths above do not cover
reversible subobject edits or interrupted multi-block saves. For each
fixture compare CLI and direct RPC first, then the published product in
play, Rune and a cold installation. Keep the old generation running until
explicit adoption. The linked checks define the expected values.

- **[11 · Terrain](../../../PROGRESS/matrix.md#design-11)** ·
  [`World.ray` and `World.cast`](../../../engine/physics/query.blood)
  provide queries. [Terrain seam](../../architecture/tooling/authoring/terrain.md#test-terrain-seam-v1)
  still needs a stroke across four tiles. Deny one neighbour and check
  the entire stroke fails. Compare the reopened slope, brush footprint,
  rendered surface and collision through eviction.
- **[18 · Mesh](../../../PROGRESS/matrix.md#design-18) and [S05](../../../PROGRESS/matrix.md#design-s05)** ·
  [`read_mesh`](../../../engine/content/mesh.blood) imports geometry.
  [Edit the rail](../../architecture/tooling/authoring/mesh.md#mesh-rowboat-v1)
  by element ID. Compare extrusion, normals and UVs on one boat and both.
  [Switching scenes](../../../editor/scenes.blood) can discard local work.
  [`Editor.change`](../../../editor/editor.blood) blocks preset changes with
  open drafts and clears selections on an accepted preset switch.
  [Scene → Mesh → Scene → Mesh](../../../PROGRESS/matrix.md#mesh-workspace-001)
  needs a way to retain both selections, views and drafts without a write.
  Repeat through reconnect and conflict. Revoke read access and check that
  protected work disappears.
- **[19 · Sprites](../../../PROGRESS/matrix.md#design-19)** ·
  [`read_texture`](../../../engine/content/visual.blood) and
  [animated atlas playback](../../../engine/render/authored_tests.blood)
  cover flat pixels and sampling. [Reopen the crab](../../architecture/tooling/authoring/sprite.md#sprite-shore-crab-v1)
  with editable cels, masks, palette and frame durations. Check transparent
  pixels and both instances across a loop and replacement.
- **[20 · Texture painting](../../../PROGRESS/matrix.md#design-20)** ·
  [`draw_asset`](../../../engine/render/authored.blood) samples published
  UVs. Compare the [hull mask](../../architecture/tooling/authoring/texture.md#acceptance-checks)
  on model and UV views through cancellation, commit, reopen and Undo.
  Check seam coverage, occluded texels, shared versus unique material
  scope and recovery after UV changes.
- **[29 · Cinematics](../../../PROGRESS/matrix.md#design-29)** ·
  [Clip sampling](../../../engine/animation/publication.blood) and
  [camera history](../../../engine/render/history.blood) lack a sequence
  edit. [Roll the cut](../../architecture/tooling/authoring/cinematics.md#dawn-arrival)
  with a trim and Foley move. Check both adjacent frames, pose and dry
  mix. Deliver an old scrub result late. Verify silence and camera return.

## Related studies

[21](../../../PROGRESS/matrix.md#design-21) has [shader artifact checks](../../../engine/render/shader_tests.blood).
Shader graphs, [22 emitters](../../../PROGRESS/matrix.md#design-22) and
[23 tile brushes](../../../PROGRESS/matrix.md#design-23) remain exploratory.
For [25](../../../PROGRESS/matrix.md#design-25)–[28](../../../PROGRESS/matrix.md#design-28),
compare Workspace graphics [tick controls](../../../editor/graphics.blood)
with `animation.sample` on a pinned publication and
[`animation test_beacon`](../../../integration/animation_tests.blood).
[Curve](../../../PROGRESS/matrix.md#design-26), [rig](../../../PROGRESS/matrix.md#design-27),
timeline and state graph editors remain open.
