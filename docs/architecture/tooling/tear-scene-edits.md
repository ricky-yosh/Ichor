# Tear pilot for authored scene edits

**M3 · Planned · Execution blocked.** [Agent guidance](../../../AGENTS.md)
names Tear for development and CI. The [merged tree](https://github.com/ricky-yosh/Ichor/tree/59d9bf9e8a425ddc5bbc9ec0540709a2bccc9586)
contains the [planned pilot](../../../PROGRESS/matrix.md#cap-agent-edit--agent-authoring-and-atomic-batch-workflow)
but no Ichor executable, host adapter, registered fixture, Tear CI invocation
or run evidence.
Wiring requires a working CLI harness. Verification requires retained [evidence](../../../PROGRESS/evidence.md) for the exact build and profile.

## Why this boundary

Tear's [model tests](https://github.com/anomalyco/tear/blob/0261c0888f33ab2eee27bf56910f56ae65d57de7/README.md)
generate action sequences and check invariants after each step. Order matters
when an intervening edit invalidates a plan. Use a test-only
[host adapter](https://github.com/anomalyco/tear/blob/0261c0888f33ab2eee27bf56910f56ae65d57de7/web/book/src/content/docs/reference/host-protocol.mdx)
to translate actions into normal headless CLI calls against one real
[JSON-RPC authority](../../decisions-made/engine-control.md). Tear's host protocol
is separate from Ichor RPC. Keep compiler diagnostics in Blood probes, isolated
validators in unit tests and tick/input replay in [engine verification](verification-design.md).

## One trial

Start each trial, shrink and replay with a fresh backend and project copy.
Use one scene, one persistent root with a name and Transform, two authorized
clients, strict revisions, fixed catalog and content generation. Disable
simulation and other writers. Discover the proposed [operations](agent-authoring.md)
via the normal CLI JSON mode. Missing operations block the case.

Tear chooses actions, clients and distinct values. Model name, position, revision
and pending plans independently. Use fresh write keys and resolve symbolic handles
each run. Preserve each plan's client, target, revision, generation and digest.

| Action | Required observation |
| --- | --- |
| Rename or set a valid position at revision N through `edit.apply` | Exactly the intended change, N+1 and one committed transaction. |
| Write a wrong-typed value or unknown field | Backend returns the catalogued typed error. A local CLI refusal alone leaves backend coverage incomplete. |
| A and B read N, A commits, B writes a different value to the same field based on N | `conflict.stale_revision` reports N+1 and changed paths. A's value survives. |
| Plan a rename followed by an invalid position | `author.batch.plan` rejects without even the rename. Planning a valid pair is also side-effect free. |
| Apply a valid pair via `author.batch.apply` | Both changes commit together at N+1 in one transaction. Repeat from a fresh plan with an intervening write and require stale rejection. |

Use one authoring transaction per batch. After each step compare the CLI's structured
outcome with an independent `session.snapshot`, `state.get` and retained transaction
stream through the snapshot watermark. Every rejection must preserve the immediate
pre-call canonical scene, persistent IDs, field versions, project revision, published
generation and transaction cursor, with zero committed events. Exclude request IDs
and diagnostics. Missing reads, stream gaps or timeouts make evidence incomplete.

Require all cases, including a valid pair that fails after preparation but before
commit. Apply the same no-change check. In a **separate development case** the
[Tear host](https://github.com/anomalyco/tear/blob/75c3f47dec1b02584140ee106148832420140ce3/web/book/src/content/docs/mbt/hosts.mdx#L51-L64)
can use [Debug setup](agent-debug.md#disposable-test-setup) to arm a one-shot
precommit failure for that apply. Use the ordinary CLI for the valid pair and
all observations of application state. Require the phase witness in the test
trace and one commit in a clean, unarmed control. Repeat setup for each shrink
and replay. Keep the normal cases independent of Debug. The fault case stays
blocked until the harness can prove the hit. Plan rejection alone cannot
establish rollback. Coverage samples
[SES-TYPE-002, SES-CONFLICT-005 and SES-ATOMIC-019](session-design.md) and
[AG-EDIT-001 and the revision case of AG-EDIT-005](agent-authoring.md).
Generation changes, crash recovery and full fault coverage remain separate.

## Reproduction and gates

Save the [shrunk failure](https://github.com/anomalyco/tear/blob/0261c0888f33ab2eee27bf56910f56ae65d57de7/web/book/src/content/docs/mbt/failures.mdx)
with test ID, assertion identity, minimized actions, model replay token, seed, exact command,
redacted requests/replies, snapshots and cursor deltas. For the fault case
also retain its name, phase and consumption record. Pin fixture and model hashes,
Tear/host versions, Ichor CLI/backend build, Blood toolchain and profile. Restore
those inputs and replay on a clean copy using the emitted
[CLI command](https://github.com/anomalyco/tear/blob/0261c0888f33ab2eee27bf56910f56ae65d57de7/web/book/src/content/docs/reference/cli.mdx)
(pattern `tear test --host '<adapter command>' --test <test-id> --replay <token>`). Confirm the same
assertion and first divergent state before retaining a regression. External process
determinism remains unproven.

Wait for [Blood](../../research/blood-experiment-plan.md) B-01 build/run, M2 core,
B-05 typed discovery and applicable B-07 local transport. Qualify reset, observation,
shrinking and replay on the real M3 path before using Tear in CI. No native Blood
binding is assumed. Count no passes until every required witness and artifact is present.
