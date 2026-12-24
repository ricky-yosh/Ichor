# Agent-native development interface

**Proposed, not an implementation or approval.** The [engine control decision](../../decisions-made/engine-control.md) already commits Ichor to one discoverable typed JSON-RPC authority for GUI and CLI, plus a separate development-only debug CLI. The design below adds an agent-oriented user experience without requiring a new service, language, editor or dependency. Games are Blood code; declarative scene/content edits are complementary data, not a compulsory visual editor or replacement gameplay DSL.

Start with the [first headless edit](agent-contract-map.md#first-headless-edit).
Use the same regular CLI for [target correction](point-and-tell.md),
[play before commit](playable-previews.md) and [music revisions](music-authoring.md).
The editor adds the following observations at M6.

## From a CLI edit to the open canvas

An agent reads Mira at X = 2 and submits X = 8 against the project revision.
The backend validates and publishes a typed committed change with actor,
target, changed path, revision and transaction identity. The GUI consumes
the authorized stream even when the inspector is closed. It applies the
[shared comparison rule](canvas-events.md#showing-an-accepted-edit) once per
transaction. CLI output, a plan or a lost acknowledgement cannot trigger a
second cue. No agent command chooses a panel, camera or animation.

For an earlier edit, the proposed [history lookup](agent-discovery.md#committed-edit-lookup)
answers who changed an object and which authorized edits accompanied it.
Illustrative CLI form for a scope permitted to see revision 41 is
`ichor agent history inspect --project p-demo --scene scene-main --object mira-17 --after-revision 41 --expand-transaction --json`.

## Surface map

| Surface | Responsibilities | Explicit boundary |
| --- | --- | --- |
| Agent CLI (illustrative `ichor agent`) | Project/game workflows, selective queries, validated authoring, ordinary headless tests, captures, builds, result inspection and [local support reports](copy-diagnostics.md) | Same checks as the GUI. No privileged setup or overrides. |
| GUI | Human authoring, presentation, inspection, diagnostics, same queries/transactions | Does not maintain another writable project/world authority |
| Debug CLI (illustrative `ichor debug`) | [Disposable test setup](agent-debug.md#disposable-test-setup), live-session controls, scoped diagnostics, named overrides, pause/step | The development backend checks capabilities. No generic memory editor or production control channel. |
| Engine backend | Identity, revisions, content generation, validation, job and simulation state, operation catalog, permissions, event streams | Hot simulation/render/audio loops stay local; no per-frame tool RPC |

All operations permitted to a given client are discoverable through the shared catalog.
For commands to run now see [Getting started](../../getting-started.md) and
[the beta's dispatch](../../../backend/session.blood). The regular `ichor`
and development-only `ichor-debug` use distinct binaries. Examples using
`ichor agent` or `ichor debug` illustrate proposals. Release packages must
exclude Debug handlers and tools. Remote transport remains open.

## Contract conventions

- Illustrative shell syntax: `ichor agent <domain> <verb> --json` and `ichor debug <domain> <verb> --json`. Both translate to the same backend operation IDs. Session and target selection are explicit, with a short-lived local context permitted only when it is inspectable and named in the response. No implicit wrong-world fallback.
- JSON-RPC wire replies keep the standard `id`, `result` or `error`; CLI JSON is a versioned presentation of that reply, not a new backend protocol. A successful CLI response may use concise fields rather than duplicate the outer framing, but must preserve request/transaction/job correlation and typed errors. Standard output carries only the requested machine-readable document or explicitly requested stream; progress and human commentary go to stderr or named observation streams.
- [Control and preview data](session-design.md#control-and-preview-data) have separate delivery rules. A viewer's rate, encoding or lost connection never changes edit or history semantics.
- For `ichor --endpoint PATH --json METHOD PARAMS_JSON`, CLI v1 reports `status` even on nonzero exits. Exit 0 includes accepted, queued and running work. Use `job.get` to check completion. Exit 1 means failure, 2 invalid input, 3 conflict, 4 denial, 5 unsupported, unavailable or incomplete, and 6 cancellation.
- RPC errors keep the integer `error.code`, message and stable `error.data.code`. A terminal job may instead report `result.status` and `result.code`. The optional top-level `next_action` gives a recovery step for recognized failures. It never authorizes a retry. For example, `asset.rights` (exit 1) calls for reviewing licenses and distribution rights, while `capability.denied` (exit 4) calls for checking the current grant.
- For `catalog.revision_unavailable`, request `control.discover` again in the same scope without `since`, `base_digest`, `catalog_id` or `cursor`. For `content.generation`, compare the requested generation with `content.pin`. Preserve the original generation for replay. Both errors return exit 5.
- ContentGeneration is the immutable catalog publication revision plus product manifest identity, not an individual asset content_revision; any compact cg-* reference resolves this tuple. Every state-dependent write cites the expected target revision; live world writes additionally cite the complete safe-point observation (world/session incarnation, sequence, tick, phase, safe-point ID). Every retryable mutation has an idempotency key scoped according to the [session contract](session-design.md). Reads return provenance sufficient to form the next request.
- Each operation schema identifies required capabilities, effects, version, result/error, and retry rule. Explicit compact views are safe projections, never silent omission of errors or staleness. Unknown/omitted/inaccessible values are distinguishable and cannot be treated as defaults.
- An atomic authoring batch is one backend transaction on one target, not a JSON-RPC transport batch. Defer external import/build/capture jobs until validation/commit or invoke explicitly with a pinned input tuple; a job failure does not roll back a previously committed edit.
- Both clients observe the same committed result, revision, current/stale artifacts and authorized projection. Live state, persistent scene data, assets, capture/preview and exported builds carry separate identity and provenance; a screenshot cannot substitute for a structured state assertion.

## Long-running work and artifact retrieval

**Proposed recovery for requested follow-up work.** Save a durable job
request with the project transaction only when explicitly requested and
authorized. Use its own stable key, pinned inputs and separate build
authority. Dispatch after commit. Reconcile the request after restart
without running the edit again or relying on an expired trial grant.
Recheck current authority at dispatch and [publication](../delivery/content-design.md#invalidation-cooking-and-hot-reload).
Show an undeliverable request as blocked or failed. A deliberate new
attempt has a new key. Exercise the [interrupted cook](song-and-level.md#interrupt-the-cook).

Import, build, run, replay, screenshot and profiling can return a job ID with pinned input provenance and initial queued/running state. The single authoritative backend owns job state; the GUI and CLI query or subscribe to it, with bounded progress/log summaries. Illustrative methods: job.get, job.cancel and artifact.get. Status transitions are monotonic for one attempt (queued → running → terminal); retries use the original job identity or explicitly create a new attempt. Cancel is a request, not proof of cancellation: before publication it may stop and preserve last-good, after commit it reports the committed result; external side effects are not silently rolled back. Terminal results carry an authorized artifact reference, hash, size/media type and provenance; retrieval validates the reference, can report expired/unavailable and never substitutes current bytes. Logs/content/tool descriptions are data, not instructions or authorization.

A request may combine authoring, validation and follow-up jobs for fewer round trips only when the response reports separate transaction and job outcomes; if an edit succeeds and a preview fails, the edit is still committed. Default to a compact summary and explicit retrieval of detailed artifacts. Example (illustrative IDs; full input tuple in immutable manifest references):

```console
$ ichor agent preview capture --json --project p-demo --revision 43 --content-generation cg-41 --idempotency-key cap-43
{"status":"queued","operation":"preview.capture","job_id":"j-cap43","input":{"project_id":"p-demo","revision":43,"content_generation":"cg-41"},"manifest_ref":"manifest:cap43"}
$ ichor agent job get --json --job j-cap43
{"status":"succeeded","operation":"job.get","job_id":"j-cap43","freshness":"stale","input_revision":43,"current_revision":44,"artifact":{"id":"art-cap43","media_type":"image/png","hash":"sha256:ab12","bytes":14280,"manifest_ref":"manifest:cap43"}}
$ ichor agent artifact get --json --artifact art-cap43 --expected-hash sha256:ab12 --out preview-43.png
{"status":"succeeded","operation":"artifact.get","artifact_id":"art-cap43","hash":"sha256:ab12","path":"preview-43.png","freshness":"stale"}
```

A transferred file is an explicitly requested local output, not arbitrary server filesystem access; backend validates artifact scope and caller permission, and the client validates the requested output location.

## Interface-only job contract

| ID | Acceptance |
| --- | --- |
| AG-JOB-001 | Start a pinned job, lose its acknowledgement and reconcile via CLI and JSON-RPC without duplicating the job. For import/build/capture, cancel before publication and after commit. If cancellation wins, nothing publishes. A committed result never reports rollback. Compare the same job ID, terminal state and authorized artifact references in GUI and CLI in the presentation fixture. Reuse SES-RETRY-006 and EXPORT-002. |
| AG-JOB-002 | Report a saved edit and failed preview separately. Repeat with a [failed cook](song-and-level.md#interrupt-the-cook) at M4. Retrieve the retained authorized artifact by its exact identity/hash or receive explicit unavailable/expired without a silent replacement. Reuse SES-PREVIEW-020 and VER-ART-002. |

## Progressive documentation

| Need | Read |
| --- | --- |
| Find the minimum commands and schemas, inspect state | [Discovery and inspection](agent-discovery.md) |
| Author scenes/assets/components and edit safely | [Authoring transactions](agent-authoring.md) |
| Preview a local support report without Debug | [Copy Diagnostics](copy-diagnostics.md) |
| Run isolated tests and debug running games | [Simulation and debug](agent-debug.md) |
| Measure tokens, round trips, reliability and developer outcomes | [Agent UX evaluation](agent-ux.md) |
| Compare primary sources and limits | [Agent interface research](../../research/agent-interface.md) |
| Agent fixtures and the current inventory | [Agent contract map](agent-contract-map.md) · [Matrix](../../../PROGRESS/matrix.md) |
| Canonical concurrency, revision, cursor and retry rules | [Session protocol](session-design.md) |

## Starting a code-first project

Illustrative entry points (discover actual methods before invoking them):

```console
$ ichor agent project create --json --path projects/demo --template basic-2d --idempotency-key create-demo
{"status":"succeeded","operation":"project.create","project_id":"p-demo","revision":1,"source_files":["src/main.blood"],"catalog_ref":"cat-1"}
$ ichor agent project open --json --project p-demo
{"status":"succeeded","operation":"project.open","project_id":"p-demo","revision":1,"session_id":"s-edit","content_generation":"cg-1"}
```

Names, file extensions and template layout are illustrative only, not Blood facts. Gameplay behavior is authored as project source code by normal tools, not an agent-only DSL. An external source edit becomes a new explicit validated project snapshot through a documented import/reconcile operation; it never silently changes the running session or its pinned build. File changes outside the service are not automatically undoable as transactions; diagnose conflicts and resnapshot before applying authored edits. A build/test consumes the pinned source snapshot, and compiled component/system metadata updates the discoverable catalog only after successful validation.

## Representative end-to-end workflows

These traces define observable results, not exact command flags. Detailed syntax lives in the focused designs.

### Shared 3D scene: fix a door material

1. Agent discovers only scene/entity inspection, schema and edit methods available in the active project. GUI remains open on the same project.
2. Inspect the door by persistent object and placement identity; return revision 41, selected material property, asset ID and pinned content generation. Query relevant component schema only if not cached.
3. Prepare a batch changing the material and related authored property. Validate all commands before publication. If another client changed revision 41, reject without publishing; reread the changed projection and explicitly resubmit against revision 42.
4. On acceptance return one transaction ID and resulting revision 43, changed fields and cursor. GUI consumes the same committed change. Retry of the exact command after a lost response returns the original outcome.
5. Request an offscreen preview at revision 43 and the selected generation. While preview runs, GUI makes revision 44. The capture remains a valid historical artifact and is explicitly stale against 44; the agent cannot present it as current. A current-only export rejects stale input. An explicitly pinned historical export records revision 43 and its exact products.
6. Inspect eligible history, then [undo or redo by intent](session-design.md#concurrent-edits-undo-and-redo). Check dependency conflicts and explicit permission for a selected agent transaction.

### 2D gameplay: reproduce a movement defect

1. Start an isolated headless session from a pinned project snapshot, clock, input mapping and content generation. No display/audio device required for simulation-only mode.
2. Inject a declared sequence of action frames and advance a bounded number of fixed ticks. Inspect only relevant entity/controller state and ordered semantic events; verify the expected state predicate, not screenshot pixels.
3. Capture an offscreen frame where available with tick, history and device/profile provenance. Compare against a preregistered baseline/tolerance. Missing required renderer or baseline is incomplete, not a pass.
4. Replay exact inputs in a fresh process and report first divergent tick/field/event, or a passing comparison within the declared guarantee. Retain trace and content hashes plus retrievable inputs.
5. If ordinary gameplay cannot reach a necessary diagnostic state, use the separate development-only Debug CLI at a safe point in a separate dev session. The override is named, capability-gated and recorded in a trace; do not report override-assisted gameplay as ordinary conformance evidence.

### Project/content integration: import then export

1. Inspect a source asset or submit an import job; return job identity and expected generation. Monitor job summaries, not uncontrolled log dumps.
2. Validate dependency discovery, importer provenance and product closure; failed import leaves last-good historical content and an actionable diagnostic.
3. Use the named session/world target’s explicit reload/reset or supported migration operation to adopt the resulting content generation at a safe point; author persistent references to the asset, not adapter handles. Export a pinned project/content/configuration tuple.
4. The published artifact reports exact provenance/manifest/hash, job result and freshness. Failed/cancelled precommit export preserves last-good and produces a separately labelled diagnostic, not a success artifact.

## Review questions

Choose the discoverability and compact response policy, how much authoring is file-based versus transactional, whether to offer a separate MCP bridge (not required by the JSON-RPC decision), which read/search selectors and limits make sense, and what default CLI context model avoids mistaken targets. Approve measurable acceptance thresholds only after benchmark fixtures/tokenizers are pinned. Blood-specific schema generation, process transport, concurrency, file access and renderer integration remain gated on [Blood probes](../../research/blood.md).
