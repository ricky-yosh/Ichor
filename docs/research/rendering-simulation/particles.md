# One impact, two kinds of state

[Research index](README.md) · [Game workflows](../../architecture/game-development-workflows.md) · [Apple Silicon protocol](measurement.md)

**Proposed scope, unverified.** `GAP-RENDER-PARTICLES` has its primary
review at M6. `GAP-RENDER-CUES` separately covers the
[warning that must survive overload](../surfaces/cues.md).

**Remove the cosmetic effect. Does the game still produce the same hits?** In a
2D room, a moving hazard crosses a tile boundary. In 3D, a projectile
strikes a breakable wall. Use fixed-tick gameplay entities, swept queries
where needed and authoritative damage events. Emit dust and sparks from
the published result. Never feed a screen-depth collision back into damage.

**Shipped precedent.** Quake III separates [game-side impacts](https://github.com/id-Software/Quake-III-Arena/blob/master/code/game/g_missile.c#L266-L327)
from a [bounded client pool](https://github.com/id-Software/Quake-III-Arena/blob/master/code/cgame/cg_localents.c#L29-L103)
that can recycle old effects. It does not establish deterministic GPU replay.

## Author once, choose the execution path

Game code should reference a versioned effect asset with spawn curve,
lifetime, space, forces, material, bounds, collision mode, seed policy and
overflow rule. An agent can revise burst size against an expected revision,
preview a pinned event stream, scrub by resetting and replaying a disposable
instance, then inspect dropped counts, bounds, active path and captures.
Keep the same asset generation in preview and play. A graph editor could
edit those parameters later. No per-particle RPC traffic.

| Path | Baseline and alternative | Honest limit |
| --- | --- | --- |
| CPU cosmetic | Bounded arrays and batched sprites first. Add ribbons or instanced meshes for 3D. | Easy inspection and simple plane collisions. Simulation, sorting and uploads grow with count. |
| GPU cosmetic | Compute into resident buffers for dense effects. Try depth collisions for visible surfaces or static distance fields for offscreen obstacles. | Dispatch, compaction, field rebuild and synchronization cost time. Depth misses hidden geometry. Use a CPU substitute only if the active recipe permits it. |
| Gameplay | Record tick, stable event ID, source, RNG stream, inputs and content generation. Deduplicate on resimulation. | A seed cannot fix unordered writes. Replaying hits and reproducing pixels are separate claims. |

Godot ships [CPU and GPU 2D emitters](https://github.com/godotengine/godot-docs/blob/4.5/tutorials/2d/particle_systems_2d.rst#L24-L35).
Its [2D GPU collisions](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/GPUParticles2D.xml#L6-L12)
use light occluders, while [3D uses dedicated colliders](https://github.com/godotengine/godot-docs/blob/4.5/tutorials/3d/particles/collision.rst#L7-L19).
Even [visibility bounds](https://github.com/godotengine/godot-docs/blob/4.5/tutorials/3d/particles/properties.rst#L147-L156)
can affect collisions. Treat these as implementation-specific constraints.

## Proposed checks

- **M3–M4 authoring.** Edit one emitter from 16 to 32 sparks via the
  shared CLI. Reject a plan for 64 made at the old revision without
  partial changes. Save, reopen and recook. At M6 inspect the same
  revision in the editor. Pin the cooked generation for preview and
  play. Replay one event in each with 32 free slots. Require per-event
  counters of 32 requested, 32 spawned, zero refused on each run.
- **M5 authority.** Record headless hits and state per tick. At M6
  repeat with effects disabled, CPU and GPU. Compare event IDs, damage
  and state against the headless run. A seed alone cannot prove parity.
- **M6 collision.** Test CPU and GPU analytic contacts separately.
  At tick 0 put two points at y = 0.99 m above an infinite line in XY
  or plane in XYZ at y = 0. Use velocities −2 m/s along Y and +2 m/s
  along X respectively, no forces and a lifetime over one second.
  After each 1/60 s step remove on first crossing of y ≤ 0.001 m.
  Require one contact and removal of the descending point at tick 30.
  The horizontal control must stay alive without contact through tick 60.
  Check event ticks and IDs both onscreen and offscreen with simulation enabled.
- **Capability control.** Separately move a 3D obstacle out of view.
  Declare the depth-only miss. Reject that mode for required hidden
  contacts. Remove compute and require the [permitted fallback or an
  explicit refusal](../../architecture/presentation/presets/changes.md#what-may-substitute).
  An unsupported path earns no collision or timing credit.

## M7 overdraw and execution cost

For each dimension, sweep 1k, 10k and 100k cosmetic sprites with identical
spawn data and lifetime. First fix screen coverage to compare CPU and GPU
simulation. Then hold count fixed and overlap translucent quads to cover
1×, 4× and 8× the screen in summed area. [Blending still shades overlapping pixels](https://github.com/godotengine/godot-docs/blob/4.5/tutorials/performance/gpu_optimization.rst#L240-L259).
Measure submission, sort, compute, blend and full-frame costs. Preserve
2D layer order. Test reduced-resolution smoke separately from crisp sparks.

Record actual shaded fragments where supported, output coverage, live and
dropped counts, peak memory and the worst frame under the [same protocol](measurement.md).
Keep depth and field collisions separate. In a separate overload run,
request 32 sparks with 16 free slots and a drop-new policy. Require 16
spawns and 16 reported refusals with the capacity reason. **Fail** on
changed hits, duplicate bursts after replay, silent overflow, incorrect
layer order or missed preregistered frame or memory limits. Exclude
runs with drops from equal-work timing comparisons.

A GPU path earns use only above a measured crossover at matching coverage
and quality. Unavailable compute or missing counters leave the corresponding
comparison open.
