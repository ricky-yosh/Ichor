# Sprite editing

[Shared edit and publication rules](README.md) · [Checks](#acceptance-checks) ·
[Shore crab fixture](#sprite-shore-crab-v1) · [Running editor](#compare-the-running-editor)

**Production sprite editing is approved.** Fix a pixel in one frame, reopen
the layered artwork and use the revision in a game. The tools, formats
and checks below are proposals.
[Design 19](../../../design/ui-images/03-assets/19-sprite-editor.png)
shows one layout. It has no dedicated interaction clip.

## What stays editable

The service owns a versioned source under a stable asset ID. Save canvas
dimensions, ordered named layers with visibility and lock state, ordered
frames with positive integer durations in project ticks, palette and pixel
data. A cel holds the pixels at one layer and frame. Address both by stable
ID across renames and reordering. A blank cel is transparent.

- **Frames.** Insert, duplicate, reorder, retime and remove frames.
  [Aseprite’s linked cels](https://aseprite.org/docs/linked-cels/)
  propagate changes across frames. [Krita distinguishes copies and clones](https://docs.krita.org/en/reference_manual/dockers/animation_timeline.html).
  Use independent copies. They cost more space but limit edits to one cel.
- **Palette.** Store ordered editable swatches with the sprite. Picking
  samples the active cel. Pencil writes the chosen straight sRGB RGBA8 value.
  Editing or reordering a swatch leaves existing pixels intact. This gives
  up the global recoloring of [indexed color](https://aseprite.org/docs/color-mode/)
  and preserves imported colors outside the palette.
- **Layers.** Add, rename, reorder, hide, lock and remove. Reject painting
  hidden or locked layers. Composite visible cels bottom up using
  [source over](https://www.w3.org/TR/compositing-1/). Match the
  [reference rasterizer](../../../../engine/render/raster.blood) by mixing
  encoded channels and rounding to nearest byte after each layer, ties up.
  Erase to transparent black. The checkerboard belongs only to the view.

### Edit one cel

Use zero-based pixels from the upper left. Map the pointer through pan and
zoom before flooring. Join consecutive pencil or eraser samples with an
inclusive one-pixel line. Step on the longer axis, rounding the other
coordinate to nearest, ties toward the larger coordinate. Replace pixels
once per stroke. Keep a rectangular selection local and include its exact
half-open bounds in the edit. Limit drawing and flood traversal to those
bounds. [Krita separates contiguous and global fills](https://docs.krita.org/en/reference_manual/tools/fill.html).
Use four-connected neighbors matching the seed RGBA exactly.
For copy or move, snapshot the source rectangle, clear it only for move,
then replace the destination from the snapshot, including transparent pixels.
Reject a destination outside the canvas before clearing anything.

The regular CLI and Rune inspect, preview and apply the same typed
JSON-RPC operations. Submit bounded stroke samples, tool, color, selection,
layer and frame IDs against the observed project and source revisions. The
service enforces scope and computes the changed bounds and pixel count
for preview and commit. Keep navigation, tool and playhead private.
Cancel a draft locally before submission. Commit a stroke as one edit.
Undo and Redo recheck the whole edit against current permissions and IDs.

### Exchange and publish

Keep [layered saves](https://aseprite.org/docs/save/) distinct from
[flat sheets](https://aseprite.org/docs/sprite-sheet/). Export each frame’s
visible layers at native size to one horizontal [PNG](https://www.w3.org/TR/png-3/)
with straight alpha. Import a single image or supply cell size and timings
to split a sheet into one new layer. Review flattening loss before export.
Pin the imported bytes, rights and credits at adoption. Reimport into a
new asset so an external save cannot replace the layered original.

Cook a matching texture and [stepped animation](../../../../tests/animation/README.md)
from one source revision. Preserve untrimmed frame bounds for stable placement.
Use cumulative tick offsets and a closing key at the loop length.
[Godot supports relative durations](https://docs.godotengine.org/en/stable/classes/class_spriteframes.html).
Integer ticks limit timing precision but give the editor and game identical
frame boundaries. Publish the pair together. Bind both published IDs to the
scene in a separate reviewed edit. A running world keeps its generation
until explicit adoption.

## Acceptance checks

- `SPRITE-001` — M4 backend and regular CLI. Apply AUTHOR-001 and AUTHOR-002
  to [sprite-shore-crab-v1](#sprite-shore-crab-v1) through direct RPC and real
  CLI on fresh copies. Require identical cel values, edit outcomes, reopened
  source, PNG round trip and cooked outputs. Check rejection, interruption,
  Undo, Redo and failed publication independently.
- `SPRITE-002` — M5 backend. Use SPRITE-001, SVC-ANIM-001 and CONTENT-009.
  Verify [frame selection](#play-and-package) and exact texels in independent
  instances across loop, replacement and revocation. Preserve simulation
  state and the old pin through publication. Repeat cold at M7.
- `SPRITE-003` — M6 Rune. Use GUI-FOUND-001, SPRITE-001 and SPRITE-002.
  Reproduce the edits interactively. Compare [running screenshots](#compare-the-running-editor)
  with 19 and the service state with the CLI after commit, cancellation,
  rejection, conflict and recovery. Measure the larger workload separately.

## sprite-shore-crab-v1

Proposed fixture, unregistered and unrun. Start with cleared original art,
8 × 8 transparent pixels, one frame and Body, Claws, Shell from bottom up.
All layers are visible and unlocked. Use hex RGBA in the following steps.

1. Paint Body red `FF0000FF` from (1,4) to (6,4) with only two samples.
   Dab (7,5). Change the red swatch to green `00FF00FF`. All seven pixels
   stay red. Select `[2,8) × [4,6)` and fill green from (2,4). Only x=2…6
   on row 4 change. The excluded pixel and diagonal neighbor stay red.
2. Deselect. Pick red from (1,4) and paint Claws at (1,5) and (2,5).
   On Shell draw `0000FF80` from (3,3) to (3,4). Expect `0000FF80` at
   (3,3) and `007F80FF` at (3,4). Hide Shell to expose clear and green.
   Show it again. Each composite has ten nonzero alpha pixels.
3. Duplicate the preceding frame three times, each time moving its two
   Claws pixels right by one together. Frame i (1…4) has red claws at
   x=i and i+1. Set durations to 2, 3, 1, 2 ticks. Swap frames 2 and 3
   and back. Check IDs, cels and durations follow. Publish G1, then bind
   the pair to one scene sprite.
4. Erase Shell (3,4) in frame 3. Undo restores blue over green. Redo
   exposes green only there. Close both clients and restart the service.
   Reopen and compare all 12 cels, palette, IDs, order and timings.
   Cook and publish G2 with the same product IDs. Export a 32 × 8 sheet.
   Only (19,4) turns green versus G1. Reimport with the same timings.
   Require identical decoded pixels, a new ID and one flat layer. Edit
   the original Shell again and verify the imported asset stays unchanged.

### Failure and recovery

Use separate copies for each fault. Cancel a move, then try moving off
canvas, painting a locked layer, a zero duration, a stale frame ID,
truncated and oversized PNGs and an unauthorized edit. Require typed
rejections and unchanged source, revision, history, events and publication.
Interrupt the erase before commit and after commit before reply. Reconcile
the original key after restart. Expect the old cel before commit and one
erase with receipt after commit. Fail a cook after texture preparation.
Keep the saved erase and G1, refuse current export, then recook and publish G2.

### Play and package

Start on G1. At 60 Hz sample ticks 0…8 at full tick weight. Expect frames
`1 1 2 2 2 3 4 4 1`. Hold a second instance at tick 2. Compare every
selected cell with its source composite. At tick 5 require `007F80FF`
at (3,4) on G1 even after G2 publishes, then green on adopting G2.
Reject mixed pairs and deny revoked reads even on a retained generation.
Check identical gameplay positions, events and ticks against a static control.

At M7 [export](../../delivery/distribution.md#export-contracts) the valid G2
scene. Cold launch without project, cache or editor. Repeat the sequence
and compare both product hashes and notices. Exclude editable cels, drafts
and test tools. A missing clip must block export and preserve the prior package.

### Compare the running editor

Follow [UI acceptance](../../../../PROGRESS/evidence.md#ui-acceptance).
Capture frame 3 with Shell active before the erase, in preview and after
reopen. Compare the whole window with 19 for pixel alignment, transparency,
cursor, palette, active layer and frame. Expect simpler fixture artwork.
Play and scrub the loop. Check each boundary and nearest-neighbor scaling.
Test pointer and keyboard targeting after pan and integer zoom. Escape and
lost capture cancel the stroke. Race a CLI edit while drawing. Preserve
focus and the authorized draft, show the conflict and require fresh review.

Run 100 single-pixel strokes across 16 frames of a 64 × 64 three-layer
sprite. Bound decoded bytes, fill area and history before allocation.
Measure p95 input-to-preview and commit latency, peak memory and bytes sent
against predeclared profile limits. Missing limits or captures leave the
claim incomplete. Record device checks separately.
