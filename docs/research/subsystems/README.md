# Subsystem research guide

Start with the row that owns your question. Each note compares approaches, links primary evidence, identifies integration risks, and proposes a way to evaluate the choice. Library names are candidates.

| Area | Research notes | Question that connects them |
| --- | --- | --- |
| Core | [World, ECS, and identity](core/world-identity.md) · [Scheduler and concurrency](core/scheduler.md) · [Scripting and extensions](core/extensions.md) | Who owns data, who can change it, and when? |
| Content | [Content map](content/README.md) · [Serialization](content/serialization.md) · [Asset pipeline](content/assets.md) | Which identities and schemas survive a build or format change? |
| Presentation | [Rendering](presentation/rendering.md) · [Lighting experiments](presentation/lighting.md) · [Anti-aliasing](presentation/anti-aliasing.md) · [Animation](presentation/animation.md) · [UI](presentation/ui.md) | Which data and clocks does each stage need to produce a frame? |
| Devices | [Input](devices/input.md) · [Audio](devices/audio.md) | How do device events and real-time callbacks cross simulation boundaries? |
| Simulation | [Physics](simulation/physics.md) · [Networking](simulation/networking.md) | Which state can be captured, replayed, or reconciled? |
| Delivery | [Platforms](delivery/platforms.md) · [Distribution](delivery/distribution.md) | What can a target run, and what evidence qualifies its build? |
| Tools | [CLI, debug CLI, RPC, and GUI](tools/control.md) | How do humans and agents discover, run, and observe the same operation? |

For cross-system choices follow the [creator workflow comparisons](../creator-workflows.md),
[rendering and simulation comparisons](../rendering-simulation/README.md),
[visual tiers](../presets/README.md), [Character Control trials](../physics/locomotion/README.md)
and [dense preview experiment](../engine-protocol/transforms/README.md).
[Check what is actually agreed](../../../PROGRESS/decisions.md#approved-decisions).

For shipped game controls, compare the [player inventory approaches](presentation/player-ui.md)
with the [same activation and focus cases](../../architecture/presentation/ui.md#one-press-one-intended-action).

**For a decision review**, read the [independent review findings](review.md), the [dependency map](../../architecture/dependencies.md), then the [current identity question](../../open-questions/scope/object-identity.md). Recommendations remain proposals until Ricky approves a decision.
