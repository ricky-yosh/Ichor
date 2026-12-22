# B · The crest and its flat twin

[Controls](fixtures.md) · [LOD rules](../../architecture/presentation/geometry/lod.md) · [Scoring](checks.md)

**Proposed matched pair.** Preserve 256 patches of 256 tufts. Centre
a 16 × 16 patch grid on (x=0, z=64). Each 8 m square contains a
16 × 16 lattice at half-metre spacing with half-step inset. Keep the
65,536 IDs, horizontal positions, upright orientation, wind phase,
cutouts, lights, side mirror and camera identical. Change only ground
height and attached roots. Use a plane at y=0 or a solid ridge with
height `max(0, 12 − 0.5 × abs(z − 64))` metres.

## Route and interventions

Keep x=0, facing +Z with zero pitch and roll. Follow (tick, y, z)
keys (0, 2, −8), (180, 14, 64) and (300, 2, −8). Cut to
(301, 30, 0) and descend to (479, 2, 112).
Hold on a gate at z=120 and open it at 540 to expose a marker at
(0, 2, 124). Put an 18 m pole at (6, 0, 96) and a sphere of radius 0.4
at (10, 6, −1). The [street sun](street.md) projects its shadow to
(−2, 0, −1), clear of grass at the start. Repeat with a crest notch,
a bridge and a withdrawn terrain tile. Offer stale skyline bins as each
change exposes a marked patch. Rebuild the reference per change.

- Within each terrain compare individual draws, a field-wide batch,
  patch instances and per-level bins. Toggle indexing and frustum with
  identical batches. Lock detail for horizon alone, general occlusion
  alone and both. Plot cost against hidden coverage on each segment.
- Compare unlimited range with explicit cosmetic cutoffs. Sweep authored
  and generated levels, then distant tree impostors on a matched added
  row. Pin wind and shadow settings. As a proposed test, promote above
  1 px error and demote below 0.7 px after eight frames. Rock between
  0.75 and 0.95 px after entering from each side. Require no switches
  inside that band. Vary zoom and cross atlas angles. Check thin stems,
  coverage and the first reveal through the notch and gate.

A ridge-only gain supports selective use. Record extra work on the flat
field even when the combined run improves.

[Next · Local detail under pressure](flight.md)
