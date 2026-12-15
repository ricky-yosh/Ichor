# What is this view actually using?

[Resolver](resolution.md) · [Shared catalog](../../tooling/agent-discovery.md#cli-and-json-rpc-flow) · [Inspection tests](../../../research/presets/negotiation.md)

**Proposed projection.** The editor's preset selector and the normal
agent CLI read the same backend record. Discover available operations
first. An illustrative read, subject to catalog registration, is
`ichor agent presentation inspect --json --target world:w4 --view v2`.

Show requested and effective values side by side. Pin observation
watermark, view, request sequence, plan revision, target and adapter,
recipe and capability digests, build and content generation. For each
field expose its type, unit, source, winning constraint, alternative
considered, reason, activation class and first effective tick or frame.
Show active deviations beside the selector and return them as
structured diagnostics. A rejected apply returns an operation error
with the field, reason and available remedies in both tools. Keep
acknowledgement, publication and first display distinct. Report delayed
GPU data with its source frame.

| Example observation | Request | Active view | Explanation |
| --- | --- | --- | --- |
| Frame 80 | Balanced, screen diffusion | Balanced, local shading | Optional intermediate format unavailable. Degraded since frame 12. |
| Frame 81 | Final for Windows | Same Balanced plan | Host lacks the target backend. Unsupported. No Final frame. |
| Frame 82 | Fast Preview | Same Balanced plan | Building the new graph. Show job and remaining dependencies. |
| Frame 90 | Fast Preview | Fast Preview | Complete plan first presented on frame 90. |

Keep desired, pending, active and last rejected requests distinct.
An authorized agent can preview a diff, apply with expected plan and
content revisions and retry by operation ID. Use [session rules](../../tooling/session-design.md#mutations-and-retries)
for conflicts and [resnapshot](../../tooling/session-design.md#events-and-convergence)
on gaps. Keep private drafts and focus intact.

A personal default only seeds a request. Live overrides belong to the
authorized preview session. Neither changes game saves, project history
or packaged defaults. Changing a shipping recipe is a separate reviewed
project edit. Filter all diagnostics by permission.

[Next · Test the resolver](../../../research/presets/negotiation.md)
