# Resolve once for each view and target

[Intent](README.md) · [Activation](changes.md) · [Failure cases](../../../research/presets/negotiation.md)

**Proposed backend responsibility.** Pin the project and content
revisions, preset table version, target recipe, actual adapter and
capabilities, observer, view, output, budget and override revision.
The same inputs produce the same plan and diagnostic order.

## Resolve in this order

1. Establish applicability and hard constraints. Game rules, cue and
   visibility requirements, asset compatibility and target limits bind
   every choice. A capability report can rule out a method. It cannot
   grant permission to remove required content.
2. For Fast Preview and Balanced start with versioned field defaults,
   then apply the preset, its platform adjustments and permitted
   session then view overrides. A view value takes precedence over its
   session. Within either scope use the last committed revision. Reject
   unknown fields, wrong units, illegal values and contradictions.
   Clearing an override exposes its predecessor.
3. For Final instead load the complete [shipping recipe](../../../research/presets/targets.md)
   for the named variant. A missing target or field blocks resolution.
   Reject active preview overrides. Offer to clear them explicitly or
   continue as a customized preview without the Final label.
4. Solve coupled settings together. Check shader variants, depth,
   motion vectors, history, compatible assets and simultaneous memory
   on the actual device. Validate any substitute against the same
   constraints before [publication](changes.md). Require a complete
   plan for the scene. For example, the floodgate's mandatory planar
   reflection excludes a probe-only path even in Fast Preview.

## What reaches each system

For example, a water record carries a reflection method enum, texture
extent in pixels and a positive refresh interval in frames. Streaming
gets byte and in-flight limits plus ordered product keys. Cosmetic hair
gets guide counts, cadence in ticks and binding IDs. The graph gets
resources, dependencies and history policy. No consumer switches on a
global tier or guesses another subsystem's defaults.

## When two views disagree

Publish immutable records under a common plan ID. Budget all views
together. For a shared cosmetic instance group compatible requests by
world, generation, binding, clock and permission scope. For example,
[rank hair groups](../../simulation/hair/continuity.md) across those views.
Choose one schedule satisfying every minimum, cap and exact target
policy. Advance it [once](../../simulation/hair/motion.md). Extract
permitted results separately and isolate view histories.

If a new view needs incompatible inputs or the combined reservation
cannot fit, refuse the new request and explain the conflict. Offer a
separate preview session. Never downgrade an existing view, exceed
Final's policy or advance gameplay to accommodate a second camera.

[Next · Handle an unavailable feature](changes.md)
