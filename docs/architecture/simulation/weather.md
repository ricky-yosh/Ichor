# Weather state and gameplay visibility

[Atmosphere target](../presentation/atmosphere/README.md) · [Runtime integration](integration-workflow.md) · [Visibility test](../../research/atmosphere/fixtures.md#concealment-control)

**Proposal.** The game chooses whether mist is decoration, a perception
rule, or both. A lighting effect alone grants no gameplay concealment.

## One weather sample

Author a world-space field or keyed zones with coverage, cloud type,
base and top heights in metres, wind in m/s, fog and precipitation
intent. Paint masks, choose vertical profiles, key front travel and
blend durations, and set stable priorities for overlapping overrides.
Specify field origin, axes, scale, wrap and boundary behavior. Cook
coarse and detailed products from the same revision.

Apply scheduled edits and resolve observer and target poses at the tick
boundary before sampling the gameplay field. Publish the decision on
that tick. Save or replicate source identity, seed, clock, front phase,
active overrides and evolving state needed to resume. Record ticked edits.
Rewind before resampling. Publish previous and current samples for
presentation. A second view never advances a front. Visual noise,
render interpolation and cached shadows cannot feed back into the rule.

A front can drive cosmetic rain in [particle passes](../presentation/atmosphere/media.md).
A game that models wet ground samples exposure and shelter on the fixed
clock, independent of visible drops, splash budgets and graphics settings.

## Who can know about an enemy?

The game defines observer and target points, blockers, thresholds,
hysteresis and exceptions such as allied sensors. One possible rule
integrates authored extinction along a sight line and hides a target
once a threshold is crossed. Use the same CPU-queryable field, units,
sample spacing and tick on every graphics setting. Pin any remembered
visibility state for replay. Resolve detection, targeting and permitted cues
before extracting a player's view.

Apply that decision to silhouettes, shadows, reflections, particles,
outlines, picking and markers. Purge old contributions when permission
changes, including temporal history and cached indirect contributions.
Partition view-dependent caches by permission. If data is missing, withhold
the protected view or target until resolved. For [networked games](networking.md)
filter protected state at the authority before replication. Keep privileged
inspection separate. Cosmetic degradation cannot bypass these decisions.

Recheck pending output against its audience and observation at the
last cancellable boundary. Drop stale contributions. For shared output
use only cues permitted for everyone receiving it or isolate the output.
Account for irreversible device queues in the [concealment test](../../research/presets/warnings.md#hidden-from-the-player).

## Native 2D

Use world XY masks, tile blockers and authored draw layers. Scroll haze
between parallax planes, modulate ambient and local lights, project a
cloud mask onto selected layers and clip shafts with [2D occluders](../../research/subsystems/presentation/lighting.md#native-2d-first).
Keep UI and pixel snapping independent. Reuse the clock, weather field
and observer policy without a 3D grid or inferred sprite depth.

[Next · Publish a view](../presentation/atmosphere/graph.md)
