# Sprite editing

[Shared edit and publication rules](README.md) · [Checks](#acceptance-checks) ·
[Shore crab fixture](#sprite-shore-crab-v1) · [Running editor](#compare-the-running-editor)

**Production sprite editing is approved.** Fix one frame, reopen the layers
and use the revision in a game. These tools, formats and checks are proposals.
[Design 19](../../../../PROGRESS/matrix.md#design-19) has no dedicated clip.

## What stays editable

The service owns a versioned source under a stable asset ID. Save dimensions,
color mode, palette, ordered layers with lock and visibility flags, and timed
frames. A cel holds the pixels at one layer and frame. Address both by stable
ID across renames and reordering.
A blank cel is transparent. Keep at least one frame and layer.

- **Frames.** Insert, duplicate, reorder, retime and remove frames.
  [Linked cels](https://aseprite.org/docs/linked-cels/) propagate edits.
  Choose [independent copies](https://docs.krita.org/en/reference_manual/dockers/animation_timeline.html)
  to limit each stroke to one cel at the cost of storage.
- **Layers.** Add, name, reorder, hide, lock and remove. Reject pixel edits
  on hidden or locked layers. Save [layer opacity](https://docs.krita.org/en/reference_manual/dockers/layers.html)
  from 0 to 255. Multiply pixel alpha by opacity, divide by 255 and round.
  Composite visible layers bottom up using [source over](https://www.w3.org/TR/compositing-1/).
  Match the [reference rasterizer](../../../../engine/render/raster.blood).
  Mix encoded channels and round each output byte per layer, ties up.

### Choose a color mode

Pick and draw the active cel’s raw [color value](https://aseprite.org/docs/color-mode/) before blending.

- **RGBA** stores straight sRGB RGBA8. Erase to transparent black. Editing
  a swatch leaves painted values intact.
- **Indexed** stores byte indices into one shared palette. Erase to reserved
  transparent black slot 0. A slot edit recolors all uses across frames
  and layers without changing indices.

Allow up to 255 opaque slots beside [transparency](https://aseprite.org/docs/transparent-color/).
Preview the affected cels and reject inaccessible or locked changes as a unit.
Convert only on a reviewed copy. Expanding to RGBA drops slot associations.
For RGBA to indexed require one exact slot match per stored value, including
hidden cels. Reject missing or ambiguous matches. [Quantization can lose color](https://docs.gimp.org/3.0/en/gimp-image-convert-indexed.html).

### Edit one cel

Use zero-based pixels from the upper left. Invert pan and zoom before
flooring coordinates. Join pencil or eraser samples with one-pixel lines,
including both endpoints. Step along the longer axis and round the other
to nearest, ties toward larger coordinates. Replace each pixel once.
[Combine selections](https://aseprite.org/docs/selecting/)
by adding or subtracting half-open rectangles in a local binary mask.
Constrain drawing and [contiguous fill](https://docs.krita.org/en/reference_manual/tools/fill.html)
to selected pixels. Flood four-connected neighbors equal to the seed’s
stored value. An empty mask selects nothing. Deselect to use the canvas.

[Float](https://docs.gimp.org/3.0/en/gimp-selection-float.html) a copy or move
as a private snapshot of masked pixels. Translate by whole pixels, flip or
[rotate](https://aseprite.org/docs/transformations/) in quarter turns within
the tight bounds. Anchor the transformed box at the chosen top left.
Escape discards the preview. Apply clears the masked source only for a
move, then replaces masked destinations from the snapshot, including clear
pixels, in one edit. Reject off-canvas results before clearing anything.

Rune and the regular CLI share typed JSON-RPC. Submit bounded samples,
tool, value, mask, layer and frame IDs at observed project and source
revisions. The service enforces scope and computes changed bounds and
counts for preview and commit. Keep navigation and playhead private.
Each stroke commits once. Revalidate scope and dependencies on Undo and Redo.

### Exchange and publish

Keep [layered saves](https://aseprite.org/docs/save/) distinct from
[flat sheets](https://aseprite.org/docs/sprite-sheet/). Export visible layers
as one native-size horizontal RGBA sheet after reviewing flattening loss.
For a single visible indexed layer at full opacity also offer indexed
[PNG](https://www.w3.org/TR/png-3/). Preserve every index, PLTE slot including
duplicates, and effective tRNS alpha. Refuse unsupported indexed palettes.
Import one image or supply exact cell dimensions and timings for a sheet.
Pin bytes, rights and credits. Reimport into a new asset to protect the source.

Validate positive dimensions, exact grid division and one positive integer
tick duration per frame. Check sums and products before allocation. For this
one-row profile enforce the [clip limits](../../../../engine/animation/asset.blood)
of 256 columns and 1,000,000,000 total ticks, and [sheet bounds](../../../../engine/content/visual.blood)
of 8192 per axis and [1,048,576 pixels](../../../../engine/content/source.blood).

Cook a texture and [stepped animation](../../../../tests/animation/README.md)
from one revision. Keep frames untrimmed for stable placement. Use cumulative
tick offsets plus a closing key at loop end. [Relative durations](https://docs.godotengine.org/en/stable/classes/class_spriteframes.html)
allow finer timing. Integer ticks match game clock boundaries. Publish both
products together, bind them in a separate reviewed scene edit and switch
a running world only on explicit adoption.

## Acceptance checks

- `SPRITE-001` — M4 backend and regular CLI. Apply AUTHOR-001 and AUTHOR-002
  to [sprite-shore-crab-v1](#sprite-shore-crab-v1) through direct RPC and real
  CLI on fresh copies. Compare both color modes, masked edits, reopened
  cels, PNG round trips and cooked outputs. Check rejection, interruption,
  Undo, Redo and failed publication independently.
- `SPRITE-002` — M5 backend. Use SPRITE-001, SVC-ANIM-001, CONTENT-009 and E2E-RUN-005.
  Verify [frame selection](#play-and-package) and decoded atlas data in two
  independent instances across loops, replacement and revocation. Keep
  state and the old pin through publication. Repeat cold at M7.
- `SPRITE-003` — M6 Rune. Use GUI-FOUND-001, SPRITE-001 and SPRITE-002.
  Compare captured playback with the decoded atlas and [running screenshots](#compare-the-running-editor)
  with 19. Match CLI state after interactive commit, cancellation, rejection,
  conflict and recovery. Measure the larger workload separately.
  Repeat with [unfinished work](README.md#keep-unfinished-work-in-rune) across workspaces.

## sprite-shore-crab-v1

[Source and rights cases](../../../../integration/sprite_tests.blood) and
[installed playback](../../../../integration/sprite_export_tests.blood) have
[Linux observations](../../../../PROGRESS/work.md#linux-dev-continuation).
Keep the running editor comparison separate. Start with cleared original art,
8 × 8 clear RGBA pixels, one frame and Body, Claws, Shell from bottom up.
All layers are visible and unlocked. Use hex RGBA in the following steps.

1. Paint Body red `FF0000FF` from (1,4) to (6,4) with only two samples.
   Dab (7,5). Change the red swatch to green `00FF00FF`. All seven pixels
   stay red. Select `[2,8) × [4,6)` and fill green from (2,4). Only x=2…6
   on row 4 change. The excluded pixel and diagonal neighbor stay red.
2. Deselect. Pick red from (1,4) and paint Claws at (1,5) and (2,5).
   On Shell draw `0000FF80` from (3,3) to (3,4). Expect `0000FF80` at
   (3,3) and `007F80FF` at (3,4). Hide Shell to expose clear and green.
   Nine pixels have nonzero alpha. Show Shell and require ten. At opacity
   128 expect `0000FF40` and `00BF40FF` respectively. Restore 255.
3. Duplicate the preceding frame three times, each time moving its two
   Claws pixels right by one together. Frame i (1…4) has red claws at
   x=i and i+1. Set durations to 2, 3, 1, 2 ticks. Swap frames 2 and 3
   and back. Verify IDs and content follow. Publish G1 and bind both products.
4. Erase Shell (3,4) in frame 3. Undo restores blue over green. Redo
   exposes green only there. Close both clients and restart the service.
   Reopen and compare all 12 cels, palette, IDs, order and timings.
   Cook and publish G2 with the same product IDs. Export a 32 × 8 sheet.
   Only (19,4) changes. It becomes green. Reimport with the same timings.
   Require identical decoded pixels, a new ID and one flat layer. In a
   disposable copy edit the original Shell again. The import stays unchanged.

### Layer and frame structure

On a copy after step 3, add a clear top layer, name it Glint and put one
opaque white pixel at (3,4) in frame 2. Move it below Body. Check white
then `007F80FF` with the same layer and cel IDs. Move it back on top.
Remove Glint, confirm all four frames match step 3, then Undo and reopen.
Require white only in frame 2 and three empty Glint cels.

Insert a one-tick blank frame before frame 2. The old second frame starts
at tick 3. Remove that three-tick frame and require a six-tick loop with
the Glint pixel gone. Undo and reopen. Check the nine ticks, restored IDs
and white pixel. Repeat with Redo. Reject removal of the last frame or
layer on a one-frame, one-layer copy.

### Mask and palette checks

On a copy after step 1, select Body pixels (1,4)…(3,4) and subtract (2,4).
Float a move, rotate clockwise and place at (7,4). Cancel, verify unchanged
pixels and repeat. Apply moves red to (7,4) and green to (7,6). Keep (2,4)
green and (7,5) red. Undo restores all four changed pixels.

Create a 4 × 1 indexed sprite with two identical red slots 1 and 2. Duplicate
`0 1 2 1` and erase the second pixel in the copy. Round trip the two frames
through indexed PNG with two one-tick durations. Require `0 1 2 1 0 0 2 1`
and the original palette. Change slot 1 to green. Exactly three pixels
change color. Undo and reopen. Reject painting with absent slot 3 or
recoloring 0. Try converting one RGBA pixel to this palette. Reject red
as ambiguous and `0000FF80` as missing. Map transparent black to 0.

### Failure and recovery

On fresh copies, reject an off-canvas move, locked layer edit, stale frame ID,
unauthorized edit, zero duration, a loop of 1,000,000,001 ticks, frame 257 and
truncated, oversized or unevenly divided sheets. Require typed errors and
unchanged source, revision, history, events and publication.
Interrupt the erase before commit and after commit before reply. Reconcile
the original key after restart. Expect the old cel before commit and one
erase with receipt after commit. Fail a cook after texture preparation.
Keep the saved erase and G1, refuse current export, then recook and publish G2.

### Play and package

At M5 sample G1 without rendering. At 60 Hz and full tick weight require
frames `1 1 2 2 2 3 4 4 1` for ticks 0…8. Hold a second instance at tick 2.
Compare decoded cells with source composites. At tick 5 require `007F80FF`
at (3,4) on G1 even after G2 publishes, then green on adopting G2 and
reacquiring both products at the same animation time.
Reject mixed pairs and deny revoked reads even on a retained generation.
Check identical gameplay positions, events and ticks against a static control.

At M7 [export](../../delivery/distribution.md#export-contracts) the valid G2
scene. Cold launch without project, cache or editor. Repeat the sequence
and compare both product hashes and notices. Exclude editable cels, drafts
and test tools. A missing clip must block export and preserve the prior package.

### Compare the running editor

At M6 capture ticks 0…8 on transparent black at 1× and 4× nearest-neighbor scale.
Match every rendered RGBA block to its selected atlas pixel.
Play, pause and scrub the draft across each tick boundary. Check previous
and next [onion skins](https://aseprite.org/docs/onion-skinning/) on frame 3.
Keep ghosts and checkerboard out of picked values, exports and game captures.

Use [UI acceptance](../../../../PROGRESS/evidence.md#ui-acceptance) on frame 3 with Shell selected before erase, in preview
and after reopen. Compare the window with 19 for pixel alignment, transparency,
cursor, palette, active layer and frame. Expect simpler fixture artwork.
Test pointer and keyboard targeting after pan and integer zoom. Repeat
the [structural edits](#layer-and-frame-structure) and verify focus follows
the selected ID through reordering. Escape and
lost capture cancel the stroke. Race a CLI edit while drawing. Preserve
focus and the authorized draft, show the conflict and require fresh review.

Run 100 single-pixel strokes on 16 frames at 64 × 64 with three layers.
Bound decoded bytes, fills and history. Require pinned budgets for p95 preview
and commit latency, peak memory and bytes sent. Record device gaps separately.
