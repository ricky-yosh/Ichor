# Scheduling

## Proposed direction

Use named schedules and typed systems with inspectable dependencies.
Start with a [serial reference execution](execution-design.md). Allow
parallel work only with proven independence and relevant B-04 evidence.
Keep simulation ticks, frame presentation and tool stepping distinct.
Apply mutations at defined synchronization boundaries.

The scheduler serves interactive and headless runs. People and agents
inspect schedules and conflicts through the same backend. Keep
[fixed-clock test steps](../tooling/verification-design.md#run-model)
available to the regular CLI. Pausing or stepping a live session and
enabling development instrumentation require [Debug capabilities](../tooling/agent-debug.md#boundary-normal-cli-versus-debug-cli).
Opening the editor grants no additional authority.

This direction is a proposal, not an approved implementation or dependency choice. See the [scheduler research](../../research/subsystems/core/scheduler.md) for evidence, alternatives, tradeoffs, Blood gates, and unresolved decisions.
