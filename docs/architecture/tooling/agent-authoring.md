# Agent authoring contract: scenes, entities, components, and assets

**Status: proposed.** This page specifies the authoring vocabulary an agent
uses through the shared service. It is intentionally code-first: typed
operation definitions are the source for JSON schemas, CLI help, and client
bindings. It does not introduce another identity or transaction system. The
session rules in [session design](session-design.md) own targets, revisions,
idempotency, event cursors, atomic commit, concurrency, and undo/redo. ECS
owns live handles and component semantics; content owns asset identity,
import, generations, and migrations; distribution owns export publication.

## Boundaries and identities

An authoring command edits a durable `project` target (a scene document,
prefab, or project metadata), unless its operation explicitly names a
`session`/`world` target. All targets include their stable scope identifier; examples with a project target use project_id p-demo. A live handle is never written to a scene file and a
project edit never mutates a running world implicitly. Promotion from a play
world is a separate, validated operation when it is eventually specified.

The command uses the existing identities, rather than copying their contracts:

| Value in an authoring request | Meaning and owner |
| --- | --- |
| `PersistentObjectId` | Authored scene object; rename/reparent preserves it and duplicate allocates a new one ([ECS-ID-001](../runtime/ecs-design.md#testable-contracts)). |
| `placement_id` | The explicit placement/override identity for one nested-scene instance; it disambiguates instances of one source object ([ECS-ID-002](../runtime/ecs-design.md#testable-contracts)). |
| `ComponentTypeId` / `FieldId` | Registered schema identities and validation rules (ECS). |
| `AssetId` | Project catalog identity; a path is a selector/metadata, never a durable reference (CONTENT-003/004 and ECS-ID-004). |
| `ContentGeneration` | The immutable catalog/product set observed by the command (CONTENT-009–011). |
| target revision and live observation | Session concurrency preconditions, not object IDs (SES-CONFLICT-005 and SES-OBS-017). |

## Operation family

The following names are illustrative operation IDs; their typed definitions
must be discoverable through `control.discover`. They are not new contract
families for the concerns already owned by session, ECS, content, or export.

| Operation | Purpose | Target |
| --- | --- | --- |
| `author.scene.create` / `author.scene.open` | Create or inspect a scene document and return its schema, revision, and root objects. | `project` |
| `author.entity.create` / `author.entity.duplicate` / `author.entity.delete` | Add, copy, or remove one authored object, with explicit parent/placement policy. | `project` |
| `author.entity.move` / `author.entity.rename` | Change hierarchy or display metadata while preserving persistent identity. | `project` |
| `author.component.add` / `author.component.remove` / `author.component.set` | Structural or field edits validated against the registered descriptor. | `project` or explicitly named `world` |
| `author.asset.reference` / `author.asset.replace` | Set or replace a reference to a compatible product in the observed generation. | `project` |
| `author.source.select` | Choose an exact editable source revision for a typed event binding. | `project` |
| `author.batch.plan` / `author.batch.apply` | Resolve selectors, validate a complete batch, and apply the resulting command list atomically. | Named target |

`author.*` is a convenience namespace for authoring; it must not bypass
`edit.apply`'s target revision, idempotency, safe-point, capability, or event
rules. An implementation may compile these operations to `edit.apply` with a
typed command payload. Reads return a consistent snapshot as defined by
`session.snapshot`; they do not create a second snapshot protocol.

The canonical authoring definitions are versioned typed source files/code
owned by the project, compiled to runtime registration, JSON Schema/OpenRPC,
and CLI help when Blood permits that generation. Runtime reflection alone is
not the source of mutation policy. A file-oriented workflow may submit the
canonical document/command payload through these operations, but it does not
silently edit files outside the service's project target.

### Common command shape

```json
{
  "target": "project",
  "project_id": "p-demo",
  "scene_id": "scene-main",
  "expected_revision": 12,
  "content_generation": "cg-41",
  "expected_observation": null,
  "idempotency_key": "agent-a:edit:73",
  "commands": [
    {"op":"entity.create","temp_id":"door","parent":{"object_id":"room-1"},"name":"Door"},
    {"op":"component.add","object":{"temp_id":"door"},"type":"Transform","value":{"position":[2,0,0]}}
  ]
}
```

For a state-dependent live `session` or `world` target, supply the
[complete observation](session-design.md#mutations-and-retries). The
[paused door edit](session-design.md#moving-a-paused-door) uses a live
handle and a maintenance safe point. Reject an incomplete or stale
observation even if the tick has stayed the same.

Selectors are resolved in this order: explicit `(scene_id, object_id,
placement_id)`, an explicit asset ID, then a user-facing path/name selector.
Names and paths must be unique within the requested scope; an ambiguous or
missing selector is an error, never a best-effort choice. `temp_id` values are
batch-local references only. The plan preserves symbolic temporary IDs in its canonical list and digest. Only apply allocates authoritative persistent IDs inside the validated transaction and returns the committed mapping; any suggested names/IDs in a plan are previews, never reservations. A batch cannot use a runtime
handle, filesystem path, or guessed numeric ID as a durable reference.

Component values are typed descriptor values, not arbitrary JSON blobs. The
descriptor supplies required fields, ranges, enum values, relationship rules,
and migration/version information. Unknown optional source fields follow the
content serialization policy; unknown required fields fail before mutation.
## Source choices and product references

Asset commands carry `asset_id`; a source path may be accepted only as an
explicit lookup selector and is normalized to the stable ID during planning.
Product references (`AG-EDIT-004`) consume already published products in
the observed `ContentGeneration`. Refuse unavailable or stale inputs under
the declared freshness policy. Never import or publish implicitly.

For [editable assets](authoring/README.md), bind the operation to the
source and dependency revisions as well as the project. Include the full
write set in planning, including any fork and placement changes.

**Proposed source edit.** [E2E-ASSET-003](../delivery/asset-workflow.md#editable-game-music)
owns the M4 check. For [a new ending](song-and-level.md), validate
the immutable source, revision, dependencies, rights and typed event map
against one prospective project snapshot. If both changes belong to that
target, version the work and select it together. Resolve a runtime product
only through a separate [cook and publication](../delivery/content-design.md#invalidation-cooking-and-hot-reload).
Never use a trial product as a published reference. If the targets differ,
show the separate saves, publish first and replan the product reference
at the new revision. Require fresh review of the changed proposal.

## Plan, validate, and commit

[Point & Tell](point-and-tell.md#correction-across-clients) can supply a
corrected reference before planning. Bind its task version to the delegated
plan and digest. Recheck the current grant and binding on every new write,
including direct calls and resubmitted lists. To play before apply, request an isolated
[playable preview](playable-previews.md). Planning alone never starts play.

`author.batch.plan` is a side-effect-free operation. It snapshots the named
target, resolves all selectors and temporary IDs, checks schema, hierarchy,
relationship, component, asset, and content-generation constraints, and
returns a canonical command list plus a plan digest. It may include symbolic IDs and diagnostics, but it does not reserve IDs or publish a file. A caller
must treat a plan as stale if the target revision or pinned content generation
changes before apply.

`author.batch.apply` accepts the canonical command list and digest, or an
explicitly scoped, expiring server-side plan token containing that same list.
The token is a cache of validated input, not an ID reservation or a commit.
The service checks token scope (principal, target, scene, revision, content
generation, complete live observation where applicable, operation/catalog version) and expiry; if missing/expired the caller may explicitly resubmit the original canonical list with its preconditions or replan. A retry of an already committed operation resolves its idempotency outcome before testing a now-expired plan token.
The service then:

1. verifies the target revision, live observation precondition when applicable,
   content generation, capability, idempotency binding, and plan digest;
2. resolves dependencies in a deterministic order (create parents before
   children, components before fields, and references after their targets);
3. validates the complete prospective document and prepares derived changes,
   inverse data, diagnostics, and one semantic event payload;
4. publishes the document and event at the session commit point, producing one
   new target revision; or
5. returns a structured error with no visible document, revision, event,
   generated ID, imported product, or partially applied command.

An authoring batch is one command payload inside one transaction; it is not a
JSON-RPC protocol batch of independent requests. The exact persistence crash
edge, durable outcome recovery, retry behavior, and event cursor are the
existing `SES-ATOMIC-019`, `SES-RETRY-006`, and `SES-CURSOR-021` contracts.
The authoring layer must report their errors and must not implement a second retry or rollback protocol. Preserve declared order for same-field writes and other semantically ordered commands; only reorder independent prerequisites when the schema defines that equivalence. A batch that spans project and world targets is
rejected unless a future explicit multi-target transaction contract is
available.

## CLI and JSON-RPC examples

The ordinary CLI is a thin client of the same typed service. Its stable form
is `ichor agent <domain> <verb> --json`; it prints machine-readable JSON only
on stdout. The examples use `plan` and `apply` verbs that map to the canonical
`author.batch.plan`/`author.batch.apply` methods, which in turn may compile to
`edit.apply`.

```console
$ ichor agent batch plan --json '{"target":"project","project_id":"p-demo","scene_id":"scene-main","expected_revision":12,"content_generation":"cg-41","commands":[{"op":"entity.create","temp_id":"door","parent":{"object_id":"room-1"},"name":"Door"}]}'
{"plan_id":"pln-8f2","plan_digest":"sha256:4f9a","expires_at":"2026-12-09T12:05:00Z","scope":{"target":"project","project_id":"p-demo","scene_id":"scene-main","revision":12,"content_generation":"cg-41"},"temp_ids":["door"],"diagnostics":[]}

$ ichor agent batch apply --json '{"target":"project","project_id":"p-demo","scene_id":"scene-main","expected_revision":12,"content_generation":"cg-41","plan_id":"pln-8f2","plan_digest":"sha256:4f9a","idempotency_key":"agent-a:edit:73"}'
{"transaction_id":"tx-204","target":"project","project_id":"p-demo","revision":13,"content_generation":"cg-41","allocated":{"door":"door-17"},"changed":["door-17"],"cursor":{"generation":"g7","sequence":185,"target":"project","project_id":"p-demo","revision":13}}
```

Equivalent JSON-RPC request (the CLI does not add a private mutation path):

```json
{"jsonrpc":"2.0","id":18,"method":"author.batch.apply","params":{"target":"project","project_id":"p-demo","scene_id":"scene-main","expected_revision":12,"content_generation":"cg-41","plan_id":"pln-8f2","plan_digest":"sha256:4f9a","idempotency_key":"agent-a:edit:73"}}
```

```json
{"jsonrpc":"2.0","id":18,"result":{"transaction_id":"tx-204","target":"project","project_id":"p-demo","revision":13,"content_generation":"cg-41","allocated":{"door":"door-17"},"changed":["door-17"],"cursor":{"generation":"g7","sequence":185,"target":"project","project_id":"p-demo","revision":13},"plan_digest":"sha256:4f9a"}}
```

An invalid batch is rejected as one result:

```json
{"jsonrpc":"2.0","id":19,"error":{"code":-32602,"message":"invalid authoring batch","data":{"code":"validation.failed","operation":"author.batch.apply","next_action":"correct_field_and_replan","diagnostics":[{"index":1,"path":"commands[1].value.position","code":"type.range","expected":"finite number[3]","actual":"number[2]"}],"target":"project","project_id":"p-demo","revision":12}}}
```

A stale apply returns the session-owned conflict shape and leaves the plan
unapplied:

```json
{"jsonrpc":"2.0","id":20,"error":{"code":-32009,"message":"authoring precondition failed","data":{"code":"conflict.stale_revision","operation":"author.batch.apply","target":"project","project_id":"p-demo","next_action":"session.snapshot_then_replan","expected":12,"current":14,"changed_paths":["scene-main/room-1/ceiling"],"plan_digest":"sha256:4f9a"}}}
```

## Concurrency, undo, and redo

Authoring uses target-level optimistic concurrency by default. A command that
was planned at revision `N` must apply at `N`; the caller rereads and replans
after `conflict.stale_revision`. Live-world authoring additionally supplies
the required observation precondition. The service may expose field-level
merge only when the operation schema declares deterministic merge semantics;
an agent must not infer that disjoint JSON paths are mergeable.

Undo and redo, including [explicit reversal of an agent edit](session-design.md#reversing-an-agent-edit), use the session operations
`edit.undo`/`edit.redo`. Authoring records enough semantic inverse information
for created/deleted objects, hierarchy, components, asset references, and
incoming/outgoing references, but does not redefine the conflict rules.
`SES-UNDO-009`, `SES-UNDO-REF-018`, and `SES-REDO-010` decide whether the
inverse is eligible. A successful undo/redo receives a new revision and event;
it never decrements an authoring revision or rewrites the original batch.

## Authoring-specific contracts

The [scene-edit pilot](scene-edit-verification.md) checks plan purity, stale writes and batch failure through the normal CLI.

These are the only new contract IDs on this page. Existing SES/ECS/CONTENT/
EXPORT IDs remain the canonical owners of shared behavior.

| ID | Contract and minimum assertion |
| --- | --- |
| `AG-EDIT-001` | `author.batch.plan` resolves every selector and `temp_id` to a canonical semantic command and digest without changing state, reserving an ID, or publishing content; missing/ambiguous selectors fail with no side effect. |
| `AG-EDIT-002` | A batch with temporary references, a new parent and child, and component edits resolves dependencies deterministically, preserves the declared order of dependent writes and maps all temporary IDs on success. On injected failure no generated IDs are exposed as committed; reuse session atomicity/persistence `SES-ATOMIC-019`. |
| `AG-EDIT-003` | Scene/entity/component convenience commands and equivalent canonical edit.apply payloads produce equivalent semantic outcomes through CLI and JSON-RPC in isolated copies of a fixture; compare symbolic-to-committed mappings, not raw allocated ID equality. Reuse ECS-ID-001–003 and ECS-COMP-001–002 for identity/storage. |
| `AG-EDIT-004` | A [product-reference](#source-choices-and-product-references) authoring command changes only the project reference and consumes an already-published compatible generation; a missing/stale product is reported without launching an implicit import or modifying content/session state. Reuse CONTENT-001–005 and CONTENT-009–018 for content behavior. |
| `AG-EDIT-005` | An apply using a plan made at an older revision or content generation is rejected with an explicit stale/conflict diagnostic and does not partially apply; a caller can replan from a fresh snapshot. (Target revision, idempotency, and live observation rules remain SES-CONFLICT-005, SES-RETRY-006, and SES-OBS-017.) |
| `AG-EDIT-006` | Compare CLI and JSON-RPC on two placements and same-tick events. [Race correction against a delegated write](point-and-tell.md#floor-to-railing) in both orders at unchanged base revision. Preserve the instruction and new binding. Correction alone makes no project edit. Reject stale tokens, lists, stripped grants and ambiguous, deleted or unauthorized references without retargeting or hidden context. Recover an earlier commit once. Test trial acceptance separately under SES-PREVIEW-024. |

## Evidence and caveats

This is a protocol proposal derived from the repository's agreed engine-control
decision, session design, ECS identity model, content lifecycle, and export
boundaries. Compare illustrative schemas with the [local catalog](../../../engine/catalog/)
and [scene operations](../../../engine/scene/). The backend uses
[bsqlite](../../decisions-made/native-storage-and-ui.md#project-persistence).
Exact ID allocation, canonical serialization, unknown-field retention,
migration ownership, multi-target transactions and authorization policy
still need profile review.

The contract inventory is a plan, not executed conformance evidence. A future
implementation review must register fixtures with the shared audit manifest,
run the AG-EDIT checks alongside their owner contracts, and report incomplete
when a required capability or content generation is unavailable. No claim of
concurrent safety, crash recovery, deterministic IDs, or cross-process
reproducibility should be inferred from these examples alone.
