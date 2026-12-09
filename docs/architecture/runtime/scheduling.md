# Scheduling

## Proposed direction

Use typed systems organized into named schedules and stable, public system sets. Derive read/write conflicts where the language permits, execute independent work in parallel, and make dependencies explicit and inspectable. Keep fixed simulation, frame/presentation, and tooling/debug stepping semantically distinct. Apply game and tool mutations at defined synchronization boundaries.

The scheduler is the common execution service for interactive and headless runs. Agents and humans should be able to inspect schedule graphs and access conflicts, pause, step, replay, and collect per-system traces through the CLI/RPC/GUI surfaces.

This direction is a proposal, not an approved implementation or dependency choice. See the [scheduler research](../../research/subsystems/core/scheduler.md) for evidence, alternatives, tradeoffs, Blood gates, and unresolved decisions.
