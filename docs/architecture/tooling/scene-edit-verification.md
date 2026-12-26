# Verify authored scene edits

**M3 · Development pilot implemented.** The [Blood harness](../../../verification/)
exercises two real command clients and a local service. See the
[integration results and limits](../../../PROGRESS/work.md#scene-edit-pilot)
and [tool experiments](../../research/blood-verification.md). The [full CI suite](../../../tools/ci/README.md#when-checks-run)
runs the pilot and both replays. Formal fixture approval remains open.

## One model and two kinds of evidence

Define the actions, preconditions, expected replies and state transitions
once in Blood, independently of production code. Check a finite domain
with `pkg/verify` and exercise longer generated histories. Include the
plan held by each client in state identity. An unchanged scene with an
outstanding plan can behave differently after another client writes.
Bound values and revisions explicitly for exploration. Never wrap a
revision or silently prune an enabled transition to claim exhaustion.
Represent expected typed rejections as explicit outcomes with unchanged
state. Do not filter them out as invalid generator inputs.

Use the same symbolic action format and expectations in an ordinary
native integration test. Generate and shrink sequences there using an
explicit tape. For each action, invoke the regular CLI against one real
[JSON-RPC authority](../../decisions-made/engine-control.md). Decode the
actual response separately. Never derive expected state from that response.
Require each case below on this path, including fixed regressions and
generated sequences. Record case hits separately from model coverage.
Do not add another model runner or mirror the backend in the adapter.

## One trial

Start each trial, shrink and replay with a fresh backend and project copy.
Use one scene, one persistent root with a name and Transform, two authorized
clients, strict revisions, fixed catalog and content generation. Disable
simulation and other writers. Discover the proposed [operations](agent-authoring.md)
via the normal CLI JSON mode. Missing operations block the case.

Generate actions, clients and distinct values from the tape. Model name,
position, revision and pending plans independently. Use fresh write keys
and resolve symbolic handles each run. Preserve each plan's client, target,
revision, generation and digest.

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
test harness may use [Debug setup](agent-debug.md#disposable-test-setup) to arm a one-shot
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

1. Pin the test ID, assertion and failure kind, profile, seed, fixture,
   model, generator and adapter hashes, Blood, `pkg/verify` and host tool
   versions, CLI/backend build and exact commands. Retain original and minimized
   symbolic actions and replay tokens, redacted requests/replies, snapshots,
   cursor deltas and the first divergence. For faults include name, phase,
   arming, consumption, sibling isolation and the unarmed control.
2. Mark each command's draws as one span. Feed `std.tape.ShrinkCursor`
   candidates to the fresh real fixture. Confirm the initial failure
   reproduces before reducing. Only keep a smaller witness for
   the same assertion, operation, fault phase and divergent state predicate.
   Reject drift, dangling plans, changed failures and missing observations.
   Retain the original if reduction stalls and report the budget used.
3. Require the harness to emit a runnable replay command with its test
   identity and token. Run that command on a clean copy. Check suite,
   seed and full tape consumption, and rebind symbolic identities. Compare
   the first divergent operation and state with the saved witness. Repeat
   against the failing build before accepting the regression, then require
   the fixed build to pass it. A replay token cannot constrain OS scheduling.
   Preserve actual ordering and external inputs. Flag an irreproducible
   failure and keep its evidence.
4. Before CI use, demonstrate fresh reset, independent observation,
   failure detection, shrinking and replay with a planted defect and clean
   control on the M3 path. Deliberately omit a stream segment and a fault
   witness to ensure neither case passes. Require B-01 build/run, M2 core,
   B-05 typed discovery and the applicable B-07 local transport. Follow the
   [covered-change policy](../../../AGENTS.md#model-based-testing) and
   [evidence rules](../../../PROGRESS/evidence.md#evidence-record).

Keep the remaining contract cases, including restricted projections,
content-generation conflicts, persistence cuts and retry after restart.
A model verdict, a CLI exit code or a passing subset cannot close a
contract. No real-process determinism claim has been established.
