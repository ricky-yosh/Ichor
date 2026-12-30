# Paint a model texture

[Shared edit and publication rules](README.md) · [Design 20](../../../../PROGRESS/matrix.md#design-20) · [Checks](#acceptance-checks)

**Approved capability** · Paint a model texture for use in a game.

**Proposed design and checks.** Follow the [CLI fixture](../../../../integration/texture_tests.blood)
and [Linux observations](../../../../PROGRESS/work.md#linux-dev-continuation).
The running editor comparison is open.

Paint a stripe across two planks. Change its finish, give a second boat
different trim and revise both after reopening the project. This edits
texture sources. A [runtime mark](../../presentation/surfaces/decals.md)
leaves them unchanged. The [current material reader](../../../../engine/content/visual.blood)
has one texture link. The channel bindings and editing operations below
need implementation. Shader graph editing is separate.

## Choose the surface and who shares the result

Inspect the project, placement, mesh, UV set, material slot and textures
by ID and revision. Pin transforms, view, viewport, occluders, source hashes
and content generation. For shared inputs, require an explicit choice.

- **Edit shared** lists authorized uses. Validate the complete set, compatible
  layouts and permission to change all affected bindings. Keep asset IDs.
- **Make unique** forks the material and edited textures with new IDs. Copy
  editable inputs and rights. Rebind just this placement. Keep untouched
  dependencies shared. [Blender's local material copies](https://github.com/blender/blender/blob/v4.5.0/source/blender/editors/object/object_relations.cc#L2746-L2749)
  illustrate the distinction. A material copy alone can still alias an image.

Use the [regular CLI and typed service](../agent-authoring.md#plan-validate-and-commit)
to inspect, plan and apply without a window. Send the bounded path, brush,
channel selection and pinned view. The service computes coverage and returns
the proposed binding changes, mask digest, changed texel counts and preview.
Recheck grants, delegated scope, uses, revisions and coverage on apply.
Reject raw patches and stale plans without disclosing hidden uses.
Commit the stroke, new assets and [source bindings](../agent-authoring.md#source-choices-and-product-references)
in one project transaction. Resolve product references only after publication.
[Undo and Redo](../session-design.md#concurrent-edits-undo-and-redo)
cover the whole change, including identities and references.

## What the brush touches

Require a visible front-facing hit on the chosen surface at press. Project
candidate texel centers from each UV triangle through the pinned camera
using barycentric weights. Check the nearest opaque hit across the whole
view at each projected center. Skip hidden and back-facing surfaces even
inside the footprint. [Blender separates occlusion from culling](https://github.com/blender/blender/blob/v4.5.0/source/blender/makesrna/intern/rna_sculpt_paint.cc#L998-L1007).

The [service projection](../../../../engine/author/texture_scene.blood)
uses editable geometry when present and otherwise the pinned publication.
[Terrain](../../../../engine/author/texture_terrain.blood) follows translated
parents, vertex heights and the collision diagonal. Omitted flat tiles
can share one rectangle. Exceeding the projection limit refuses the
whole stroke. Standalone screen quads, nested worlds and animated poses
still need a matching projection. A [refusal](../../../../engine/author/texture_terrain_tests.blood)
prevents painting through them.

Cover visible islands independently across a seam. Never connect distant
atlas coordinates with a painted line. Count shared triangle edges once.
Reject missing, degenerate, out-of-range or [overlapping UVs](https://helpx.adobe.com/dimension/desktop/using/exporting-model-uvs.html)
including mirrored islands that would silently paint another face.

- **Continuous brush.** Sweep a disk along the path including endpoints.
  A click gives one disk. Size is the diameter in viewport pixels. Set
  hardness as the fraction of radius at full strength. Fall off linearly
  to zero at the rim. A hard disk includes its rim. Take maximum coverage
  over the path so a return pass within the stroke cannot build up opacity.
- **Spaced brush.** Stamp at the start and every chosen distance along the
  path. Carry residual distance across input samples. With falloff weights
  `w` and flow `f`, coverage is `1 − product(1 − f × w)`. Multiply either
  brush's result by stroke opacity once. [Painter's brush controls](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/painting/paint-tools/paint-brush)
  separate flow from stroke opacity. More stamps cost more work.

## Keep the material editable

Save immutable base maps, rights, extent, mesh and UV revisions, channel
bindings, ordered layers and strokes with stable IDs. Retain brush settings,
values and sparse coverage tiles. Tiles cost storage but allow recomposition
after losing the camera, caches and session history. Recolor, hide, reorder
or remove a stroke without flattening the source.

Accumulate paint over transparent layers in stroke order per enabled channel.
[Erase](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/painting/paint-tools/eraser)
multiplies that layer's selected channel coverage and premultiplied value
by one minus eraser strength. Keep earlier strokes. Composite visible
[layers](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/interface/layer-stack/layer-stack)
bottom up over the base. Multiply layer coverage by opacity and a paintable
linear mask from 0 to 1. Switching the displayed channel leaves writes unchanged.

| Material input | Mixing and storage |
| --- | --- |
| Base color | Decode sRGB, mix in linear light, encode once. Preserve straight alpha and material tint. |
| Occlusion, roughness, metallic | Mix each scalar in [0, 1] linearly. Declare map and component per input. Preserve every unselected component, including spare packed bytes. |
| Tangent normal | Decode linear XYZ, transform into a common frame using the pinned tangent basis and handedness, blend, normalize and encode in the destination basis. Refuse missing bases and zero vectors. |

[glTF materials](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#materials)
distinguish RGB transfer, scalar components and normal vectors. Pin the
[packing recipe](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/export/output-templates/creating-export-presets)
and reject conflicting assignments. Cook separately. Extend island edges
into unused [gutters](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/technical-support/workflow-issues/export-issues/texture-dilation-or-padding)
before generating mipmaps. Keep padding out of the source. Filter in each
channel's working space and renormalize normals. Check island separation
at each required level. Report saved revision, cook, published generation
and world pin separately.

### Recover after reimport

Stop applying strokes on mesh, UV or resolution drift. [Painter reprojection](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/features/uv-reprojection)
can move marks when geometry changes. Stage a separate revision. Map new
texel centers to old UVs through matched faces, corners and barycentric
weights. Transfer base maps, masks and strokes, converting normal frames.
Show before and after with unmapped or ambiguous regions highlighted.
Require complete correspondence and explicit acceptance. On gaps, correct
the mapping or retain the old binding. Cancellation keeps the old work editable.

## Acceptance checks

Use fresh copies of **hull-paint-v1**. Pair the numeric case with
`mesh-rowboat-v1` for the design 20 comparison. Round encoded bytes to nearest.

| Input | Exact setup |
| --- | --- |
| Model | Two adjacent front-facing quads span an orthographic 80 × 40 viewport, split at x = 40. A third front-facing quad spans the same viewport behind both. An opaque red post covers x = 50–60 across the full height. |
| Material | Unlit, white tint, nearest sampling. Start with a black opaque 32 × 8 RGBA8 atlas. Use zero-based top-left coordinates, with centers at half units. |
| UVs | Map the quads left to right, top to bottom. In texel units their horizontal bounds are [2, 6], [10, 14] and [18, 26]. Each spans y = 2–6. |
| Stroke | Hard continuous white, 50% opacity, 12 px diameter. Drag (15, 15) → (65, 15) → (15, 15) in one gesture. Repeat with intermediate points every pixel. |

### A second boat and a layered finish

For **hull-coat-v1**, reuse that geometry with a second instance outside
the view. Share a material with black base color and a linear RGBA8 map
set to (17, 32, 96, 211) for occlusion, roughness, metallic and spare data.
Use the same path at full opacity on two layers. Write only color and
roughness. Use red and byte 224 below, blue and byte 64 above with a 0.5 upper mask.

| Operation on a fresh copy | Expected result |
| --- | --- |
| Composite both | RGB (188, 0, 188), packed (17, 144, 96, 211). |
| Fully erase upper roughness only | Same RGB, packed (17, 224, 96, 211). Undo restores both original composites. |
| Hide the upper layer or move it below the opaque red layer | Red and 224. Hiding the lower layer alone gives RGB (0, 0, 188) and 48. |
| Cook both visible in original order | Extend edges by two texels. In mip 1 from a linear 2 × 2 box filter, gutter samples (3, 1) and (4, 1) both give RGB (137, 0, 137) and packed (17, 88, 96, 211). |

- `TEXTURE-001` — M4 backend and regular CLI after AUTHOR-001, AUTHOR-002 and CONTENT-001.
  Compare real CLI and direct JSON-RPC plans and commits for hull-paint-v1
  and [hull-coat-v1](#a-second-boat-and-a-layered-finish).
  The white stroke changes exactly row 3, columns 3, 4, 5, 10 and 12 to
  (188, 188, 188, 255). Column 11 behind the post, rear island and gutters
  stay black. Undo restores black. Redo restores the same five. Save, close,
  clear derived data and reopen. Recolor the saved stroke cyan. Require
  (0, 188, 188, 255) at those five centers with the same mask.
  In a copy, shift the first island one texel right. Reproject and expect
  columns 4, 5, 6, 10 and 12. Cancel or break correspondence in separate
  runs and require the original mapping. A full-opacity 40 px soft dab
  at zero hardness gives half coverage 10 px from its center.
  With 10 px stamp spacing, full opacity and half flow, require coverage
  0.75 at x = 45 and 0.5 at x = 65 on the original path at y = 15.
  Blend unit normals (0, 0, 1) and (0.6, 0, 0.8) halfway in a common basis.
  Require (1, 0, 3) / √10 within 1e-6 per component before quantization.
  Check the layered results after reopen. Shared edits affect both boats.
  Forking changes one. Undo the first stroke and its fork together. Reject
  an implicit shared edit, miss, UV overlap, alpha write, zero diameter,
  forged mask, revocation or stale mesh. Require a typed reason and no new
  revision, event or history. Run the [interruption checks](#recover-a-stroke) on the fork.
- `TEXTURE-002` — M5 backend after TEXTURE-001 and AUTHOR-002.
  Fail the cyan cook and refuse stale export. Retry and publish. The running
  world keeps the black hull until [explicit adoption](../../delivery/content-design.md#invalidation-cooking-and-hot-reload).
  Offline, resolve the material at the original five UV centers before and
  after adoption. Require black then the decoded cyan values. In the atlas
  with one texel of padding, (6, 3) and (9, 3) match cyan while (11, 3)
  stays black. Check the fork's packed map and mip samples above. Compare
  unrelated product hashes and game state with the control.
- `TEXTURE-003` — M6 Rune after TEXTURE-002 and GUI-FOUND-001.
  Select a binding and change color and size. Compare the drag preview
  on model and UVs with the service plan on release. Apply explicitly.
  Match the CLI mask. Render the adopted unlit hull at y = 15. Require cyan bytes
  at x = 15, 25, 35, 45 and 65 and the red post at 55. Inspect roughness
  alone, then the composite. Escape or lost capture drops the drag preview.
  A competing CLI edit before apply shows a conflict and preserves focus.
  Repeat with [unfinished work](README.md#keep-unfinished-work-in-rune) across workspaces.
  Replan explicitly. Exercise Undo, Redo, reopen and cook failure. Inspect
  the saved stroke through the CLI after each transition.

### Recover a stroke

Interrupt the first stroke. On restart, reconcile the original project,
writer, key and payload. Before commit, require old bindings and no stroke.
Only after confirming no commit, replan and explicitly submit a new edit.
For a lost reply after commit, recover the retained receipt and one effect
for the authorized writer. Under [SES-RETRY-006](../session-design.md#mutations-and-retries)
deny revoked access and report `outcome.unknown` for expired or unavailable
results. Denied, expired or unresolved retries must never execute the stroke.

### Compare and ship

Compare running-app screenshots with the [design 20 PNG and clip](../../../../PROGRESS/matrix.md#design-20).
Check hull framing, Paint panel, cursor and swatch. Match teal and resize
around 0–3 s, outbound and return passes around 3–8 s. Test UV refresh,
layers, cancellation and failure independently. Record missing references
and deviations under [UI acceptance](../../../../PROGRESS/evidence.md#ui-acceptance).
Repeat with 100 strokes of 256 points on a 2048 × 2048 hull texture.
Measure p95 input-to-preview latency, peak mask memory and cook time. Pin
profile limits first. Exceed the path limit by one point and reject the whole stroke.

At M7 repeat TEXTURE-002 on a cold [export](../../delivery/distribution.md#export-contracts)
under EXPORT-001 through EXPORT-005 without project or cache access.
Match the generation, material samples and notices. Exclude editable
sources, masks, drafts and painting tools from the game.
