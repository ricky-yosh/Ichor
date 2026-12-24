# Paint a model texture

[Shared edit and publication rules](README.md) · [Design 20](../../../../PROGRESS/matrix.md#design-20) · [Checks](#acceptance-checks)

**Approved capability** · Paint a model texture for use in a game.

**Proposed design and checks** · No fixture, runtime result or UI comparison yet.

Paint across two planks of a hull. Reopen the project, recolor the stripe
without repainting it and inspect the material in play. This edits a texture
source. A [runtime mark](../../presentation/surfaces/decals.md) leaves that
source unchanged. The first comparison uses an opaque, static model with an
existing UV map. Additional channels, brush presets and layer tools remain open.

## What the brush touches

1. **Pin the surface.** Inspect the project, object, mesh, UV set, material
   slot and texture by ID and revision. Bind the view, transforms, viewport,
   occluders, source digest and content generation to the plan. Show affected
   uses. Require a dedicated binding for this check. Reject shared targets
   before painting so an edit cannot recolor a second boat.
2. **Pick visible texels.** Require a front-facing hit on the chosen surface
   at press. Project each candidate texel center through its UV triangle
   into the pinned view using barycentric weights. Check the nearest opaque
   hit in the whole view at that position. Skip hidden and back-facing
   surfaces even within one brush width. [Blender separates occlusion from culling](https://github.com/blender/blender/blob/v4.5.0/source/blender/makesrna/intern/rna_sculpt_paint.cc#L998-L1007).
3. **Cross seams in the view.** Cover both visible UV islands independently.
   Never draw a line between distant atlas coordinates. Count shared triangle
   edges once. Reject missing, degenerate, out-of-range or
   [overlapping UVs](https://helpx.adobe.com/dimension/desktop/using/exporting-model-uvs.html)
   across the target, including hidden faces that would reuse painted pixels.
4. **Apply opacity once.** Sweep a hard disk along ordered viewport points,
   including both endpoints. A click gives one disk. Include centers within
   half the diameter in viewport pixels. Union the coverage for one stroke.
   This avoids gaps between input events and double blending on a return pass.
   [Substance 3D Painter](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/painting/paint-tools/paint-brush)
   distinguishes stroke opacity from the flow of individual stamps.
5. **Edit base color RGB.** Decode sRGB, mix in linear light by stroke
   opacity and encode the composite to the nearest 8-bit sRGB value.
   Preserve straight alpha, material tint and every other channel. Reject
   unsupported channel writes. [glTF base color](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#material-pbrmetallicroughness-basecolortexture)
   illustrates why color and coverage need different treatment.

## Save and revise

Use the [regular CLI and typed service](../agent-authoring.md#plan-validate-and-commit)
to inspect, plan and apply without a window. Send the bounded path, brush
parameters and pinned view. The service computes coverage and returns the
affected binding, mask digest, changed texel count and preview. Recheck
authority, scope, revisions and coverage on apply. Reject client-supplied
pixel patches. Rune previews locally while dragging. On release, compare
the service plan with that preview before accepting the stroke.

Save the immutable base image and its rights, UV layout digest, extent and
ordered strokes under the texture ID. Give each stroke an ID, versioned
coverage mask, color and opacity. Store only touched mask tiles. Recompose
from the base after changing or removing a stroke. Masks cost space but
survive loss of the view and session history. [Painter reprojection](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/features/uv-reprojection)
can move strokes when geometry changes. Refuse a changed mesh, UV layout
or resolution until the author reviews a new binding. Keep the old work readable.

One accepted stroke is one project transaction. Undo and Redo restore the
whole edit under [history checks](../session-design.md#concurrent-edits-undo-and-redo).
Cook separately. Regenerate [edge padding](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/technical-support/workflow-issues/export-issues/texture-dilation-or-padding)
in unused gutters before filtering. Keep it out of editable masks. Validate
island separation for the profile's filtering footprint. Rebuild the affected
texture, material and scene closure. Report saved revision, cook, published
generation and world pin separately.

## Acceptance checks

Use **hull-paint-v1** on fresh copies. Specify this numeric case and a
rowboat for comparison with design 20 in the same fixture manifest.

| Input | Exact setup |
| --- | --- |
| Model | Two adjacent front-facing quads span an orthographic 80 × 40 viewport, split at x = 40. A third front-facing quad spans the same viewport behind both. An opaque red post covers x = 50–60 across the full height. |
| Material | Unlit, white tint, nearest sampling. Start with a black opaque 32 × 8 RGBA8 atlas. Use top-left origins, coordinates at pixel edges and centers at half units. |
| UVs | Map the quads left to right, top to bottom. In texel units their horizontal bounds are [2, 6], [10, 14] and [18, 26]. Each spans y = 2–6. |
| Stroke | White, 50% opacity, 12 px diameter. Drag (15, 15) → (65, 15) → (15, 15) in one gesture. Repeat on a fresh copy with intermediate points every pixel. |

- `TEXTURE-001` — M4 backend and regular CLI after AUTHOR-001 and CONTENT-001.
  Compare real CLI and direct JSON-RPC plans and commits. Both paths change
  exactly five texels on zero-based row 3 at columns 3, 4, 5, 10 and 12 to
  (188, 188, 188, 255). Column 11 behind the post, the rear island and
  gutters stay black. Undo restores black. Redo restores the same five.
  On clean copies, interrupt just before commit or just after it but before
  reply. Reconcile the key on restart. Expect zero or one stroke respectively.
  Retry with that key and require one stroke in both cases.
  Save, close, clear derived data and reopen. Recolor the saved stroke cyan.
  Require (0, 188, 188, 255) at those five centers with the same mask.
  Separately try a miss, missing or overlapping UVs, shared binding,
  alpha write, zero diameter, excessive path, forged mask, revoked grant
  and concurrent mesh replacement. Require a typed reason and no further
  edit, revision, event or history change.
- `TEXTURE-002` — M5 backend after TEXTURE-001 and AUTHOR-002.
  Fail the cyan cook and refuse stale export. Retry and publish. The running
  world keeps the black hull until [explicit adoption](../../delivery/content-design.md#invalidation-cooking-and-hot-reload).
  Sample the adopted material at y = 15 and x = 15, 25, 35, 45 and 65.
  Match cyan bytes above. At x = 55 require the red post. Inspect the cooked
  atlas separately. With one texel of edge padding, (6, 3) and (9, 3) match
  cyan while (11, 3) stays black. Check unrelated product hashes and game
  state against the control.
- `TEXTURE-003` — M6 Rune after TEXTURE-002 and GUI-FOUND-001.
  Select the binding, change color and size, drag, review and apply. Compare
  brush footprint, model, UV preview and committed result to the CLI mask.
  Escape or lost capture during drag drops the preview. A competing CLI edit
  before apply shows a conflict and preserves focus. Replan explicitly.
  Exercise Undo, Redo, reopen and cook failure in the running editor.
  Inspect the saved stroke through the CLI after each transition.

Compare running-app screenshots with the [design 20 PNG and clip](../../../../PROGRESS/matrix.md#design-20).
Check hull framing, Paint panel, brush cursor and swatch. Match the clip
at about 0–3 s for teal and resize, 3–8 s for outbound and return passes.
Check UV refresh, cancellation and failure independently. Record missing
states and deviations under [UI acceptance](../../../../PROGRESS/evidence.md#ui-acceptance).
Repeat with 100 strokes of 256 points on a 2048 × 2048 hull texture.
Measure p95 input-to-preview latency, peak mask memory and cook time. Pin
profile limits before the run. Exceed the path limit by one point and
require rejection without a partial stroke.

At M7 repeat TEXTURE-002 on a cold [export](../../delivery/distribution.md#export-contracts)
under EXPORT-001 through EXPORT-005. Remove project and cache access.
Match the generation, material samples and required notices. Exclude editable
sources, masks, drafts and painting tools from the game.
