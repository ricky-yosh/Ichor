# Sculpt terrain across a tile boundary

[Design 11](../../../../PROGRESS/matrix.md#design-11) · [shared edit and publication rules](README.md) · [Acceptance checks](#acceptance-checks)

**Production terrain sculpting is approved.** Shape a ridge, reopen it
for another pass and walk across the same ground in a packaged game.
The representation, controls and checks below are proposals. Paint,
procedural generation, scenery and the exact panel remain outside this decision.

## Keep the ground editable

Bind a persistent scene object to a stable terrain asset ID. Pin its
source revision for editing. All uses of that ID in one generation
resolve the same cooked surface. Review the shared effect or fork and
rebind the selected placement before changing just one use.
Start with a finite, axis-aligned XZ grid, a translated origin, positive
sample spacing and one signed 32-bit Y height per vertex, all in millimetres.
One height per position keeps edits local and excludes overhangs. Compared
with [Unreal's scaled 16-bit heights and duplicated edges](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine),
32-bit samples cost twice as much per height and preserve a 1 mm step.

Version the grid, bounds, tile span and encoding. Index immutable sample
blocks by signed tile coordinates and digest, in Z then X order. Use
[floor division](../../runtime/streaming/seams.md) and half-open tiles.
The positive outermost sample belongs to the last tile. Each corner has
one writable owner. Only derived products copy borders.

[Houdini documents the cost of caching versus replaying strokes](https://www.sidefx.com/docs/houdini/nodes/sop/heightfield_paint.html).
Use the [large input rules](README.md#large-inputs-and-recovery) to persist
changed blocks before committing the new index and bindings together.
Fit the index and remaining snapshot within the [128 MiB database limit](../../../../storage/README.md).
Pin exact block versions for Undo, Redo and active readers. Reopening or
reversing an edit must work even after the brush algorithm changes.

## One brush path

Use the [regular CLI and typed JSON-RPC](../agent-authoring.md#cli-and-json-rpc-examples)
to create flat ground, bind it and read a region. Plan a stroke with
`author.batch.plan`, inspect changed bounds, samples and uses, then discard
or submit via `author.batch.apply`. The service computes the patch from
the pinned source, brush version, ordered XZ points and fixed settings.
Recheck project, source, placement, generation, capabilities and delegated
scope on each request. Check reads, including the smoothing border, and
writes separately. Deny the whole stroke if a tile is out of scope.

1. Quantize hits on the original surface to integer millimetres. Resample
   the swept path once per grid vertex using its minimum horizontal distance
   `d` to any segment, including endpoints. A click is one point. Duplicates,
   retracing and collinear subdivisions add no strength. A second stroke does.
2. Use [inner and outer brush rings](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-brushes-in-unreal-engine).
   Set a positive radius `R` in mm. Strength `s` and falloff `f` are fractions
   in `[0, 1]`. Weight `w` is zero at and beyond `R`. Inside, use one through
   `R(1 − f)` then taper linearly to zero. Clip at the true outer edge.
3. Add `s × w` times a displacement to each original height.
   Raise and Lower use +1000 and −1000 mm. [Flatten](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-flatten-tool-in-unreal-engine)
   and Smooth use `target − original`. Flatten holds the first hit's height.
   Smooth targets the original 3 × 3 mean, counting only in-bounds samples.
   Round distance and final height to the nearest millimetre, ties to even.
   Reject overflow, invalid hits or unavailable interior samples as a unit.

## Publish and play

[Unity delays collision and visibility rebuilds](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/TerrainTools.PaintContext.ScatterHeightmap.html).
During a drag, preview only the local patch. After save, cook changed
cells and every neighbour that reads changed samples. Include a one-sample
halo for normals. Invalidate affected bounds, distant proxies and horizon
tests. Compare incremental results with a clean cook. Publish one
[content generation](../../delivery/content-design.md#invalidation-cooking-and-hot-reload)
with matching surface, collision and any required routes.

Use the diagonal from minimum XZ to maximum XZ in each quad for picking,
near rendering and [physics](../../../decisions-made/physics-backends.md).
[Coarser collision saves memory at a cost in accuracy](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-collision-guide-in-unreal-engine).
Keep full collision resolution in playable cells across visual presets.
Stitch distant levels or hold compatible neighbours. Subtract a local
origin before narrowing coordinates. Pin the old world until explicit
[adoption at a safe tick](../../runtime/streaming/activation.md) or restart.
Block entry into missing ground even if a proxy is visible.

Bound path points, affected samples, undo bytes and simultaneous old
and new products before starting work. Process only intersected blocks
and their dependencies. For [streamed profiles](../../runtime/streaming/residency.md)
pin these through use, release after the last consumer and reject work
that cannot fit. Compare cold and warm input-to-preview latency, commit
and cook time, worst traversal stall, dirty bytes and peak memory against
predeclared profile budgets. Missing limits leave the claim incomplete.

## Test terrain-seam-v1

[Source and process cases](../../../../integration/terrain_tests.blood) exercise
the shared service and a cold game. See [current runs and limits](../../../../PROGRESS/work.md#linux-dev-continuation)
for host coverage. The brush comparison still needs the running editor.
Prepare disposable copies at project P10 and generation G4. Bind a flat
17 × 17 grid from −8 to +8 m on both axes, 1 m spacing, four tiles of
8 × 8 quads meeting at (0, 0). Use XZ metres and Y millimetres below.
Use two terrain IDs for the same initial heights. Leave the second scene
bound to the untouched ID and an unrelated object intact.

### Author and recover at M4

1. Run the regular CLI against the real service. Raise from (−2, 0) to
   (2, 0) with 3 m radius, 35% strength and 60% falloff. Repeat on copies
   with intermediate points, a pause and a retrace. Each plan leaves P10
   intact. Apply once to P11. Require 45 changed samples summing to 10,834 mm.
   At X = 0 and Z = 0, 1, 2, 3 expect 350, 350, 194, 0. Check all four tiles.
2. Close and reopen P11. In separate copies repeat the stroke with Lower
   to restore flat ground, flatten from (0, 2) to (0, 0) at full strength
   to get 194 at the centre, and smooth once at (0, 1) with radius 2 m,
   full strength and zero falloff. Require 298 at (0, 1) and 181 at (0, 2)
   in either tile traversal order.
3. In fresh runs cancel before apply, deny one required neighbour, exceed
   a bound, send radius zero, revoke access or race another writer. Check
   [typed refusals](../scene-edit-verification.md#one-trial). Have a peer
   verify no change from each rejected request. Interrupt before and after
   commit. Reconcile the original key on restart. Require P10 or exactly
   one P11 transaction, event and receipt with intact blocks.
4. Fail a P11 cook. Keep P11 editable and G4 current in the catalog. Refuse
   current export. Retry the cook, Undo to flat P12, Redo to P13 with P11
   heights and reject the late P11 result. Separately, a conflicting edit
   must block reversal. Cook P13 afresh and publish G5. Preserve both controls.

On another P10 copy click (8, 8) with a 1 m radius, zero falloff and
0.1% strength. Require one +1 mm sample owned by tile (0, 0). Repeat
at (−8, −8) for tile (−1, −1). Check that neither stroke wraps or creates
a tile. At (0, 0) try 0.05% and 0.15% on fresh copies. Expect 0 and
2 mm after rounding. Reject a 1 mm raise of the maximum signed height.

### Cross the seam at M5

Keep G4 flat until adoption. In G5 require the control terrain's original
hash and zero centre height through restart. On the edited terrain cast
down from Y = 2000 at (0, 0) and (2.5, 0.5). Expect 350 and 329 within
1 mm. The opposite diagonal
would give 350 at the second point. Walk (−2, −2) to (2, 2) and back.
Require continuous support without duplicate seam contacts. Repeat after
eviction and across an origin shift at an X offset of 2²⁰ m + 10 mm.
Withhold one collider and refuse entry. Reject an unsupported required
shape before tick zero.

Repeat on a 256 × 256 tile grid with 64 × 64 quads per tile. Stream a
bounded working set across the central seam and back. Edit with one of
the four source blocks cold. Fetch it and its required neighbours or
refuse the whole edit. Check local heights against the small fixture.
Trace loaded, dirty, pinned and evicted blocks. A local stroke must not
page in the whole grid. Delay one old-generation reader through eviction
and verify its blocks stay available only through the lease.

### Use the brush in Rune at M6

Compare [running-app screenshots](../../../../PROGRESS/evidence.md#ui-acceptance)
beside design 11 with pinned camera, scale, viewport and build. Match the
footprint on a slope, surrounding controls and Raise preview (about 0–4 s),
strength adjustment from 35% to 63% (4–6 s) and second pass (6–8 s).
Record scenery and layout differences. On a separate P10 copy repeat the path twice
at those strengths. Expect 350 then 980 at the centre. Verify 1.2 m and 3 m
rings, keyboard adjustment, saved and active revisions and CLI parity.

Test each brush through hover, drag, review, apply, Undo and Redo. Escape
or lost capture cancels a drag. Reject a miss or stale frame. Let the CLI
commit first. Keep the conflicting draft for review, refresh and explicitly
replan. Preserve camera, focus and selection. Reopen the single-pass G5
fixture. Compare the rendered surface and picks with M5 across presets.
Retain failure captures too.

### Cold package at M7

Install G5 without source, editor or cache. Verify the exact product hashes
and exclude authoring history. Repeat the M5 probes and applicable render
checks. Reject a mismatched collider before play. Report per device.

## Acceptance checks

- `TERRAIN-001` — M4 backend and regular CLI require AUTHOR-001 and AUTHOR-002.
  Run [terrain-seam-v1](#author-and-recover-at-m4) through all four brushes,
  reopen, failure, reversal and publication. Compare heights and revisions.
- `TERRAIN-002` — M5 backend requires TERRAIN-001, PHYS-CAP-001 and PHYS-OBS-001.
  Verify [adoption, hits and traversal](#cross-the-seam-at-m5) and repeat in
  the [M7 cold package](#cold-package-at-m7).
- `TERRAIN-003` — M6 GUI requires TERRAIN-001, TERRAIN-002, GUI-FOUND-001,
  GUI-CMD-002 and RENDER-SNAP-001. Compare [design 11 and interactions](#use-the-brush-in-rune-at-m6)
  with saved sample values and the same generation's gameplay observations.
  Repeat with [unfinished work](README.md#keep-unfinished-work-in-rune) across workspaces.
