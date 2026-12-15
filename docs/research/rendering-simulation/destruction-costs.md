# Catch the worst impact frame

[Three scenes](destruction-scenes.md) · [Common measurement protocol](measurement.md) · [Milestones](../../../PROGRESS/destruction.md)

**Proposed screens, unverified.** Use the reference M2 Mac mini, 16 GB,
native arm64 release, Metal at fixed 1080p, 60 simulation ticks/s. Follow
the common protocol for build, capture and thermal controls. Pin geometry,
queries, damage log, worker count and device settings. Run 30 randomized
pairs per variant and size. Separate first-use from prewarmed runs.
Save the randomization seed, trial order and matched undamaged control
on the same camera and streaming schedule. Report paired differences and
the common bootstrap interval. Claim speed only for equivalent outcomes.
Keep separate records per dimension, backend, device and profile. Headless
runs supply tick and state evidence only.

## A spike can move to a later frame

Tag input, fracture publication, first contacts and follow-on failures
with tick and submitted frame IDs. Track each impact from request through
its last dependent contact burst, navigation rebuild and settled snapshot.
Include delayed jobs, upload, fences and cleanup. Extend the shared 600-tick
run for both arms if needed. Fail an unfinished case at its preregistered
timeout. Break results down by scene, size and cold or warm start.

- **Worst impact frame** in ms across every run, its run/frame ID, stage
  and delta from the matched control at the same elapsed frame. Also give
  the largest paired increase, even if on another frame. Show the direct
  hit and deferred peak separately. Retain whole-frame p50/p95/p99 and max.
- Use completion intervals unpaced and actual present intervals paced,
  including missed presents. Report worst simulation tick separately,
  CPU critical path, GPU time, transient and resident bytes, and request
  to visible change. Keep instrumented traces separate from timing runs.

| Scene and comparison | Count and time | Additional failure |
| --- | --- | --- |
| A · Same wall opening from cooked vs live pieces, then off-seam and arch variants | Cut, contour repair, shape creation, publication, path refresh, first visible gap and landing | Wrong clearance, early arch release, any collision gap before commit or missed tick-120 opening on the scheduled case |
| B · Connectivity vs load sharing, then stress and live-cut variants | Dirty nodes/bonds, iterations, wave delay, cut and collider cook, active bodies, contact pairs and first-landing spike | Wrong survivor for the declared rule, early or extra release, missing second split or replay divergence |
| C · Persistent individual bodies vs grouped sleeping proxies | Active bodies/contacts, broad-phase pairs, dirty regions, blocked-query latency, rebuild backlog, GPU overdraw, save and join bytes/time, peak memory | One unsafe route, changed clearance, duplicate rubble or a stale region surviving the rebuild deadline |

As a first 60 Hz screen require the [common p95 rule](measurement.md),
**no impact-window completion interval or break tick above 16.67 ms**,
and identical gameplay over 100 pinned replays. Flag paced misses
separately. Propose 60 ticks from final obstacle change to a current route
in C, including induced queue pressure. Freeze timeouts, tolerances, memory
and contact limits before running. A failure rejects that profile or size,
never the underlying feature. No budget has been approved.

For the [accumulation run](destruction-scenes.md#can-the-world-keep-accumulating-rubble)
record live and retired IDs, resident bytes, save and delta sizes, restore
time, wake and merge counts, clearance error and outstanding work per cycle.
At equal occupancy after checkpoint compaction and expiry of the declared
history window, fail on lost blockers, leaked reservations, undrained
queues or growth beyond the preregistered storage and latency envelope.

## Keep the small overload control

Break eight 16-piece barriers at once in each dimension. Reserve four
dynamic gameplay bodies per barrier, allow at most 96 cosmetic fragments
for two seconds total across the scene. Fail on more than 32 dynamic
gameplay bodies, excess contacts, an orphan collider or a late opening.
A ninth barrier tests admission. Use a prevalidated swap only if it
preserves required passage and interactions, otherwise reject that setup
before play. These limits belong only to this test.

[Next · Sequence the evidence](../../../PROGRESS/destruction.md)
