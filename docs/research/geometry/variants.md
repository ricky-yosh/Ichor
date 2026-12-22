# Small controls inside the three routes

[Fixtures](fixtures.md) · [Failure rules](checks.md) · [Milestones](../../../PROGRESS/geometry.md)

**Proposed variants.** Reuse the same inputs across methods. Keep these
results separate from the timing of the unmodified routes.

- **Native 2D street.** Use 32-unit tiles and a chunk seam at x=0.
  At 1 and 2 pixels per unit centre Y on 0. Pan the right edge through
  (tick, x) keys (0, −32), (300, 32), (599, −32). Use the same initial
  origin for a half-speed background, full-speed play layer and
  half-opacity foreground moving with play. At y=0 place the light,
  blocker and receiver at x=96, 64 and −64. Animate a centred 32-unit
  square at the origin with 8 units of padding. At x=−48 move two more
  from y=±16 through zero at 300 to ∓16 at 599. Break Y ties by ID.
  Compare with exhaustive drawing. Fail lost clips, layers, blending,
  shadows, changed order or pivot drift over 1 px. Repeat at the
  [tier boundary with a neighbour missing](../presets/tile-switch.md).
- **Character in the shop.** Add a rigged `walker` with the existing
  [hair handoff](../../architecture/presentation/character-shading/hair.md).
  Hold the street eye. Move the root from (−4.8, 0, 6) to (−3.4, 0, 13)
  across 600 ticks. Its reflected ray hits the pane at
  `15 x / (30 − z) = −3` throughout. Magnify that reflection. Loop a
  pinned 60-tick walk from phase zero. Turn the head from 0° to 60°
  over ticks 240–270 and back by 300. Fix wind and clip hashes. Change
  mesh, hair representation, material and guide budget separately,
  then together. Apply [edge limits](checks.md) to part and sockets.
  Fail detached roots, stale motion, extra simulation steps or a solver
  reset when repeating with a camera cut. Compare gameplay hashes.
- **Resident gallery.** Pin a generation during a level change and
  change only view size, then field of view. Check projected error and
  view-local invalidation. Force a stale author edit and a broken rebuild.
  Require no partial publication. Withdraw an instance with pending
  detail. Require no draw in the next authorized snapshot and no reuse
  of pinned storage until retirement.
- **Observer boundary.** Repeat the [weather control](../atmosphere/fixtures.md#concealment-control)
  with exhaustive drawing, caches warm and the simplest fallback.
  Hidden targets must stay absent from restricted mirrors, shadows,
  picks and diagnostics. Compare per-tick gameplay hashes and ordered
  events across 100 same-build replays including presentation disabled.

[Next · Record the cost](costs.md)
