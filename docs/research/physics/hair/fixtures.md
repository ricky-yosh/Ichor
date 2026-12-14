# Four tests for production hair motion

[Target](../../../architecture/simulation/hair/README.md) · [Failure checks](checks.md) · [Apple Silicon costs](costs.md)

**Proposed fixtures, unregistered.** Follow the [physics protocol](../evaluation/benchmark.md).
Pin rig, scalp, curves, rest frames, collision surfaces, thickness, gravity,
wind, pose tracks, cameras and expected contacts by hash. Use metres, Y up,
seed `0x1C40_2026`, 600 ticks at 60 Hz and a settled initial state.
Interpolate scripted ramps with smoothstep. Save the sampled tracks.
Run headlessly first, then observe identical inputs in the renderer.

## A. Turn, snap and settle

Tie 96 guides of 20 nodes, 27 mm between nodes, at the back of the head.
Drive eight visible followers per guide. Yaw from 0° to 150° over ticks
60–72, hold, then return over 120–132. Apply a lateral 5 m/s gust at
66–108. Stop and measure recoil, head contact, peak stretch and settling.
Repeat without wind and at twice the turn speed.

**Sprint variant.** Accelerate from rest to 6 m/s over ticks 30–60,
hold speed through 120 and brake to rest by 132. Turn the travel direction
90° over 60–90. Layer a 3 Hz running cycle, 30 mm vertical head excursion
scaled by speed, and the same head turn in world space. Save the complete
pose track. Replay with identical rotations and no translation to isolate
inertia.

Repeat both with a 40 mm crop, 24 six-node fringe guides and eight 70 mm
flyaways. Pin the base third of the fringe to the scalp. Mark the intended
part, hairline and areas of scalp that must stay covered.

## B. Brush a moving shoulder

Run a loose three-turn curl (20 mm radius, 50 mm pitch) and a three-lock
braid (six labeled crossovers) as separate variants. Use 48 samples per
guide. Replay the same recorded collar surface for every solver.
Turn 90° and raise the shoulder 10 cm over ticks 60–120. Sweep a deforming
collar 5 cm across the lock and back over 120–180. Reverse the pose by
240. Require contact with the shoulder and collar, then release. Include
a fold onto the same guide and two locks crossing under a gust.

Pin contact regions, weave markers, rest pitch and handedness. Compare
plain proxies, a closer surface, volume pressure and explicit pairs.
Include a straight clamped strand with a 90° end twist and release as an
orientation control. A centerline alone cannot pass that test.

## C. Same instant, different discontinuities

Branch from the moving pose at tick 69. At tick 70 either move the body
10 m with 90° yaw, jump to an incompatible animation pose, or cut only
the camera. Keep a no-change branch and a second observer. Lock detail.
Check the first destination sample, subsequent recovery, reset reasons,
collider age and unaffected view. Repeat from a [saved checkpoint](replay.md)
and after a long pause. Reject a hair trail spanning the teleport.

## D. Promote a crowd

Track 32 moving characters with one near, seven middle and 24 far. Every
90 ticks exchange the close-up with a distant character while others cross
a detail threshold.
Test near (384 × 40), middle (96 × 20), far (24 × 12) and animated-only
motion. Hold visible geometry constant to isolate guide changes. Repeat
with the final follower maps, an oscillating camera, two views and all 32
requesting promotion together. In overload, rotate the designated priority
character and withdraw excess requests after 30 ticks. Log actual guide
counts, deferrals, visible errors and peak overlap. Separately sweep one
close-up to 1,536 × 48 to find the limit.
Counts are workload inputs, never product ceilings.

[Next · Identify the first failing sample](checks.md)
