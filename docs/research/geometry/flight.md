# C · Carved gallery under pressure

[Controls](fixtures.md) · [Residency rules](../../architecture/presentation/geometry/streaming.md) · [Scoring](checks.md)

**Proposed scene.** Make two galleries with distinct content hashes.
Each has walls at local x=±4, two rows of 32 four-metre modules per
wall along +Z. At 256 × 256 quads per module this gives 16,777,216
source triangles per gallery before trim. Vary carved relief by module.
Match borders, mark seam pairs and add thin arches, recessed lettering
and a high-contrast background behind closed joins. Pin UVs, material
boundaries, normals, lights and shadow views. Keep both coarse sets ready.

## Fork one replay

Fly from (−3, 2, 4) to (−3, 2, 112) by tick 359. Set pitch and roll
to zero, yaw −20° from +Z, positive toward +X. Compare holding that
heading with yawing another −180° over ticks 360–371. In a third
run cut at 360 to the same local position in gallery two at yaw 180°.
Hold position to 383, then travel back to z=8 by 599, holding each
final heading. Keep a fixed probe in gallery one.

Compare partitioned conventional levels, fixed resident clusters,
adaptive resident groups and paged groups with identical error targets.
Freeze visibility for the detail comparison. Repeat with full culling.
If residency exceeds the cap, report the excess and use the fully
resident run only as a diagnostic control.

## Force the missed deadline

Start with warm detail, then repeat with roots only in the destination.
Hold required refinements for 12 frames after the cut. Separately corrupt
a child, cancel a request, exceed the cache and replace a generation
with an old upload in flight. Force the conventional path as well.
Check every cut for holes, incompatible edges, duplicate surfaces,
wrong materials and stale completion. Record frames to target detail,
unmet requests, churn, upload waits and maximum completion interval
through final retirement. Count cooked bytes including fallback products.

Add simultaneous eye, cascade and probe requests above a declared
per-view limit. Require bounded queues and complete coarse coverage.
After demand falls back inside budget, apply the recovery deadline to
**each** waiting view. Fail if one is starved by the others.

[Next · Decide what fails](checks.md)
