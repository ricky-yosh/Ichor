# Token-efficient agent discovery and reads

**Status: Proposed.** This is a narrow companion to the [shared-session
protocol](session-design.md). It specifies how an agent finds the smallest
useful description of a running Ichor service and reads selected state without
downloading a large OpenRPC document or world snapshot. It does not replace
the session protocol's authority, revisions, permissions, transactions, or
cursor rules.

## Design in one paragraph

The engine publishes one versioned operation/type catalog for the CLI, GUI,
and agents. `control.discover` returns a compact, capability-filtered index;
an agent then asks for named operations, schemas, examples, or errors using
an explicit projection. Results are deterministically ordered and bounded by
item/byte limits, with opaque page cursors. Catalog revisions support
`since`/delta requests and cache validation. A parallel `state.inspect` read
uses a consistent snapshot watermark, path/type projections, redaction, and
pagination. References are stable IDs, so a caller can progressively expand
only what it needs and detect a changed catalog or stale read instead of
guessing.

## Existing contracts this refines

The session design already requires a discoverable typed operation catalog,
runtime capability filtering, a consistent `session.snapshot`, and structured
redaction (`SES-DISC-001`, `SES-READ-003`, `SES-CATALOG-013`, and
`SES-REDACT-022`). Its target revisions, observation watermarks, and cursor
semantics remain authoritative. The IDs below are new acceptance tests for
the agent-facing projection and efficiency behavior; they intentionally do not
rename or duplicate those existing contracts.

## Shared catalog model

The authored typed definitions remain the source of truth and generate runtime
registration, OpenRPC/JSON Schema, CLI help, and client bindings. Runtime
registration may add plugin entries, but the service exports one catalog
identity:

```json
{
  "catalog": "operations",
  "catalog_id": "engine://project-acme/operations",
  "catalog_version": "2026.12",
  "revision": 42,
  "digest": "sha256:…",
  "server": {"engine": "…", "build": "…", "schema": "…"},
  "entries": [
    {"id":"state.inspect", "version":"1.1", "kind":"operation",
     "summary":"Read a bounded authorized projection",
     "target":"project|session|world", "effects":"read",
     "requires":[], "params_ref":"schema:StateInspectParams",
     "result_ref":"schema:StateInspectResult"}
  ],
  "next": null,
  "cursor_binding": {"digest":"sha256:…", "projection":["summary"], "namespace":"state"}
}
```

An entry's ID and major version are stable references. `summary`, tags, and
ordering are presentation metadata; a schema or error compatibility change
requires the versioning policy in the session design. The index does not
inline parameter schemas, examples, or every field. A client can request
`projection:["summary"]` (the default), then expand selected IDs with
`projection:["params","result","errors"]`. `$ref` values refer to catalog
schema IDs and are not arbitrary filesystem or network URLs.

The catalog has separate namespaces for `operations`, `types`, and (when
enabled) `verification`. A type descriptor can identify fields, constraints,
relationship kinds, and supported reads, but cannot grant mutation authority.
Operation metadata carries target, side-effect class, required capabilities,
retry policy, and structured error references as required by
`session-design.md`.

### Example catalog entries for review

For [supervised tasks](point-and-tell.md#correction-across-clients), expose
the permitted grant, inspection, correction and revocation operations with
the task reference and version requirements. Check access again at use.

Illustrative schemas, unregistered. Discover by capability in both clients.
Mutations use the [shared preconditions and retry rules](session-design.md#mutations-and-retries).

| Proposed operation | Input and result |
| --- | --- |
| `presentation.inspect` | Personal workspace ID and optional target and view IDs → saved preset and preference revision, [requested and effective plans](../presentation/presets/inspection.md) where available. |
| `presentation.workspace.set` | Personal workspace ID, expected preference revision, preset enum and target ID for Final → new preference revision. No project or panel write. |
| `preview.capture` | Existing [job proposal](agent-interface.md#long-running-work-and-artifact-retrieval) with optional [one-run selection](../presentation/presets/resolution.md#choose-the-preset-first) → pinned plan and capture job or refusal. No preference write. |
| `author.component.set` / `state.inspect` | For the optional [Character Control trial](../../research/physics/locomotion/control.md), set the locomotion field on a prefab or placement with mode, policy reference and fallback as applicable. Return the edit revision. Inspect the spawned instance for effective mode, generation and reason. |

Check filtering and CLI/RPC parity with AG-DISC-001/004. For
`state.inspect`, also check AG-READ-001. Discovery grants no authority.

## CLI and JSON-RPC flow

The normal agent CLI and development debug CLI are thin clients of the same
service. `ichor agent <domain> <verb> --json` is the normal headless surface;
`ichor debug <domain> <verb> --json` requests explicitly gated development
capabilities. Both map to the same typed catalog method names. Machine mode
emits JSON only (no decorative stdout), including request/operation ID, target
scope, revisions, observation watermark, and pinned content generation when
relevant; it must not parse help text. Examples (abbreviated):

```sh
ichor agent catalog discover --json --namespace state --projection summary --limit 50
ichor agent state inspect --json --target world:w4 --objects live:w4:e17:g2,live:w4:e18:g4 --paths transform.position,health --projection values,field_revisions
ichor agent catalog discover --json --since 42 --catalog operations --catalog-id cat-1 --base-digest sha256:…
ichor debug session pause --json --session play-17 --idempotency-key dbg-pause
```

Equivalent requests use the shared JSON-RPC endpoint:

```json
{"jsonrpc":"2.0","id":1,"method":"control.discover","params":{
  "catalog":"operations", "projection":["summary"],
  "namespace":"state", "requested_capabilities":[], "limit":50}}
```

```json
{"jsonrpc":"2.0","id":2,"method":"control.discover","params":{
  "catalog":"operations", "ids":["state.inspect"],
  "projection":["params","result","errors","examples"],
  "max_bytes":12000, "max_depth":8, "cursor":null}}
```

Responses carry `catalog_version`, `revision`, `digest`, `projection`, and
`generated_at`/server identity where useful. A response with `next` is only a
partial page; it is not a complete catalog. `limit` and `max_bytes` are server
enforced. `next` is an opaque cursor accepted as `cursor` on the same
operation; it is bound to catalog ID/digest/revision, namespace, selected IDs,
projection, limits, and the authorized client context. A cursor from another
scope or catalog returns `catalog.cursor_invalid` rather than being
interpreted. The service has a documented minimum response floor for protocol
metadata and an entry summary. If the requested budget is below that floor, it
returns a minimal typed limit error using the documented protocol error floor (which is independent of the requested payload budget). When a single entry exceeds the permitted payload, return the typed oversized-entry error and authorized entry reference; it never emits invalid JSON or silently truncates
a member. The machine-readable error is an integer JSON-RPC code plus an Ichor
code in `error.data.code`, for example:

```json
{"jsonrpc":"2.0","id":2,"error":{"code":-32042,
  "message":"catalog entry exceeds response budget",
  "data":{"code":"catalog.entry_too_large","entry_id":"state.inspect",
    "truncated":true}}}
```

## Progressive disclosure and deltas

1. **Index:** fetch IDs, versions, summaries, tags, target, effects, and
   references. Sort by stable ID and return the catalog revision.
2. **Selected operation:** fetch parameter/result/error schemas and only the
   requested examples, compatibility notes, or capability details.
3. **Selected schema:** expand `$ref` IDs, with a depth and byte budget; retain
   `$ref` when the budget is exhausted.
4. **Read state:** invoke `state.inspect` with the operation's schema rather
   than asking the catalog for a live world dump.

For a known revision and matching `catalog_id`/`base_digest`, `since` requests a delta. The response includes
`base_revision`, `revision`, `added`, `changed`, and `removed` IDs. Removed
entries are tombstones containing ID, prior version, and reason code when
permitted. If the base is outside retention, has an incorrect base digest, or is from another catalog identity,
return `catalog.revision_unavailable` with the current revision and require a
fresh index. The result includes the new digest; never apply deltas whose base digest differs from the cached base or infer a renamed
operation by similarity. A catalog cache key includes its authenticated authorized projection identity as well as catalog/build/revision/digest; a changed permission set invalidates cached pages/deltas, and the backend re-authorizes every request. Cache validation is not authorization.

Capability filtering is applied before projection, and omission is not proof
of security: as in the session design, an unauthorized raw method still gets
`capability.denied`. Any `requested_capabilities` parameter is only a
non-authoritative filter intersected with capabilities derived from the
authenticated client/build; it can never grant access. A shipping build must
not register development-only handlers.

## Selective, consistent reads

`state.inspect` is a read operation, not a second authority. Its request
names a target and either at.revision for an authored/session edit snapshot or at.observation for a live safe-point snapshot (with target revision). A current read can explicitly request the latest authorized safe point; it returns the full precondition for subsequent writes. An exact historical read may succeed if the immutable observation remains retained; stale requested observations are never silently substituted. For example:

```json
{"jsonrpc":"2.0","id":3,"method":"state.inspect","params":{
  "target":{"kind":"world","id":"w4"},
  "at":{"revision":41,"observation":{"epoch":"e4","session_incarnation":"sess-9","world_incarnation":"w4",
  "sequence":990,"tick":90,"phase":"maintenance","safe_point_id":"sp-7"}},
  "objects":["live:w4:e17:g2","live:w4:e18:g4"],
  "paths":["transform.position","health"],
  "projection":["values","field_revisions"], "limit":100,
  "max_bytes":16000, "cursor":null}}
```

An authored query instead uses params such as:

```json
{"target":{"kind":"project","id":"p-demo"},"at":{"revision":41},"objects":["scene-main:door-17:placement-2"],"paths":["material.asset"],"projection":["values"],"limit":1}
```

The result identifies an explicit `target` scope (`project`, `session`, or
`world`) and stable scope ID, target `revision`, observation
epoch/incarnation and watermark/safe point where applicable, catalog digest,
authorized projection, and `items`; each item has a stable semantic
object/entity ID, requested fields, and field revisions when available. `next`
pages within the same snapshot watermark and is bound to the target,
observation identity, projection, paths, limits, catalog digest, and authorized
client context. If the watermark cannot be held, return
`read.snapshot_expired` and require a new request; do not combine pages from
different snapshots. A target-level revision and a live observation sequence
are distinct, as already specified by `SES-OBS-017`.

An abbreviated successful response is structurally unambiguous:

```json
{"jsonrpc":"2.0","id":3,"result":{
  "target":{"kind":"world","id":"w4"}, "revision":41,
  "observation":{"epoch":"e4","session_incarnation":"sess-9","world_incarnation":"w4",
    "sequence":990,"tick":90,"phase":"maintenance","safe_point_id":"sp-7"},
  "catalog_digest":"sha256:…", "projection":["values","field_revisions"],
  "content_generation":"cg-41","items":[{"object_id":"live:w4:e17:g2","fields":{"transform.position":{"state":"value","value":[2,0,0],"field_revision":3},"health":{"state":"unknown","reason":"not_applicable"}}},{"object_id":"live:w4:e18:g4","fields":{"transform.position":{"state":"value","value":[1,0,0],"field_revision":5},"health":{"state":"value","value":100,"field_revision":2}}}],
  "next":null}}
```

The [paused door edit](session-design.md#moving-a-paused-door) uses this
revision and observation. A retained read cannot authorize a stale write.

Paths are explicit field IDs or schema paths; wildcard expansion is opt-in and
bounded. `projection:["values"]` omits diagnostics, while
`["values","field_revisions","provenance"]` opts in to them. A redacted
field is represented as `{ "state":"redacted" }`; an unavailable field is
`unknown` with a reason. Neither may be rendered as null or treated as a
successful complete read. Large collections use stable item IDs and a
server-issued cursor, not array offsets that shift during edits.

## Committed edit lookup

**Proposed M3 read.** Expose `history.inspect` through the normal CLI and
JSON-RPC over the [session's retained committed edits](session-design.md#concurrent-edits-undo-and-redo).
For example, an agent asks which edits touched Mira since its last check.
An authorized result might show a designer moved X from 2 to 8 and changed
a camera anchor in the same transaction.

- Supply the stable project target, scene and persistent object ID (plus
  placement when needed), optional field IDs and either an exclusive visible
  starting revision or an exclusive transaction cursor from an authorized
  project read or the last completed lookup. Bind this opaque start cursor
  to caller, authorization epoch, target, projection and stream generation.
  This cursor is distinct from page continuation and simulation checkpoints.
  Never match a reused name. Reject out-of-scope starts without confirming hidden revisions.
- Freeze an upper transaction watermark at the first read. Return matches in
  commit order with scoped transaction references, affected paths and a
  server-authenticated, policy-approved actor label or `unknown`. Ignore
  caller-supplied names. Include each before/after value only when retained
  and authorized for that historical version under current permissions.
  On a visible path use the same unavailable marker for withheld and
  unretained historical endpoints to conceal the reason.
- Optional expansion includes permitted sibling changes only for a visible
  match. Authorize matches, siblings, values and attribution **before** sorting,
  counting, constructing metadata or paging. Omit hidden rows entirely.
  Expose only revisions intentionally visible to this scope. Never expose
  raw sequence gaps, hidden sibling counts, global totals or raw actor IDs.
- Apply row and byte limits to expanded output too. Group by transaction,
  continuing oversized groups with the same reference. Return an explicit
  size error if one projected row cannot fit. Issue opaque `next` only for
  more authorized rows. Bind it like [selective reads](#selective-consistent-reads)
  to the caller, authorization epoch, target, filter, expansion, projection,
  limits, catalog, stream generation and fixed interval. Reauthorize every
  page. Reject changed scope without data or metadata. Return a scoped
  cursor for the next poll only after the last complete page, even if empty.
- If retention or a stream reset prevents proving coverage, return
  `history.incomplete` without a new cursor or a claim of no changes. Discard
  partial pages and establish a fresh authorized baseline. An unavailable
  value alone does not imply missing transactions.

For a scope mismatch, withhold even revision hints allowed by the general
error guidance. Only report a reset as `history.incomplete` after verifying
the caller and scope. A denied caller cannot probe stream changes.

This reads existing journal entries only. `session.subscribe` handles delivery
and reconnect, `state.inspect` reads one retained state, and [Activity](canvas-events.md#showing-an-accepted-edit)
replays visual comparisons. Undo and Redo write compensating transactions
that can themselves appear here. Exclude simulation ticks, runtime observations,
drafts and rejected attempts.

### Scoped history fixture

Also compare the [other read and recovery channels](client-authority.md#when-the-occurrence-itself-is-private)
under the same permissions. A history-only result covers just this lookup.

Run CLI and RPC from equivalent scoped start cursors with one row per page
and identical permissions that hide global revisions.
In both runs expose two X writes by authorized actors, with an authorized
anchor edit in the second transaction. Allow the first change (2 → 8) and the final value 10, but deny access
to the second write's before value in both. In one run only, interleave a hidden write of a private X value
and add a hidden sibling to the second transaction. With expansion off then
on, require identical visible rows, counts, continuation presence per page,
expanded siblings and exposed metadata after normalizing opaque tokens while preserving their equality relationships.
Require the visible 2 → 8 and unavailable → 10, two rows without expansion
and three with it. Neither the private
value nor its author may surface. Narrow access after page one to exclude
the second transaction. Retry both the original start cursor and the continuation. Require rejection
without rows, metadata or tokens. A fresh authorized read must exclude the
revoked transaction. Separately expire retention and require
`history.incomplete`. Verify zero mutations throughout.

Run these additional cases through both clients. Compare normalized results
and verify that reads never advance the project revision or undo stack.

- **AG-READ-002 · Identity and attribution.** Start before renaming Mira,
  edit X after the rename, delete her and reuse the name on another object.
  Query only X at the original ID and placement with expansion off. Require only the
  original matching X edit, even with another placement present. Forge the
  writer label and require the authenticated label or `unknown` under policy.
  Drop only the retained before value and require the same unavailable marker
  as for a denied endpoint, with complete transaction coverage.
- **AG-READ-002 · Journal membership.** Commit 2 → 8, then let that client
  Undo and Redo. Expect three distinct ordered transactions ending at 8,
  2 and 8 under [SES-UNDO-009 and SES-REDO-010](session-design.md).
  Repeat with the [authorized second client](session-design.md#reversing-an-agent-edit)
  performing both operations. Verify attribution and links to the first edit.
  Interleave a draft, tick, observation, denied reversal and rejected write.
  None adds a row.
- **AG-READ-003 · Boundaries.** Start at the first write by visible revision
  and equivalent start cursor separately. Exclude that write. Split the
  expanded second transaction by byte limit, preserving its reference.
  Append a third write between pages. Require each authorized path once,
  no poll cursor until the final page and no final `next`. The next poll
  returns only the third write, then an empty poll still yields a cursor.
  Repeat with hidden siblings and require identical page boundaries. Below
  one visible row's size require an explicit error without truncation.
- **AG-READ-003 · Recovery.** Swap caller, target, filter, expansion, catalog digest, limits
  or projection individually on continuation. Reject each without results,
  metadata or tokens. Reject a page token used as a start and make a hidden
  start indistinguishable from an unknown out-of-scope one. Reset the stream
  between pages. As with retention loss, require `history.incomplete`, no
  replacement cursor and a fresh authorized baseline after discarding partials.

## Errors and compatibility

Discovery/read failures are JSON-RPC errors with an integer protocol `code` and
stable Ichor `data.code`, for example `catalog.revision_unavailable`,
`catalog.cursor_invalid`, `catalog.projection_invalid`,
`read.snapshot_expired`, `read.limit_exceeded`, `capability.denied`, and
`validation.failed`. Error data should include the requested scope and current
revision where safe, but must not leak hidden schema or field names. If the caller is authorized to know a field exists but not its value, return opaque redaction. Otherwise an unknown path and a hidden path have the same unavailable response shape, count and diagnostics; wildcard expansion cannot reveal hidden names. Tests compare denied/unknown projections including metadata and bounded timing behavior under the declared threat model.

The service may add optional projection members without changing a major
operation version. Removing or changing required members, field meaning,
error semantics, or ID identity requires the catalog compatibility/versioning
rule and CI drift check. Clients must ignore unknown optional members and
reject an incompatible major version explicitly.

## Evidence and caveats

- [JSON-RPC 2.0 specification](https://www.jsonrpc.org/specification) is
  primary evidence for request, response and error messages only; it does not define
  catalogs, pagination, deltas, permissions, or snapshot consistency.
- [OpenRPC specification](https://spec.open-rpc.org/) is primary evidence for
  a machine-readable JSON-RPC method description and `$ref`-style schemas; it
  does not define Ichor's effect, capability, revision, or read semantics.
- [Bevy Remote documentation](https://docs.rs/bevy_remote/latest/bevy_remote/)
  is implementation documentation showing discoverable reflected operations
  and transport separation. It is not evidence for Ichor's transaction,
  authorization, or token-budget policy.
- The repository's [control research](../../research/subsystems/tools/control.md)
  and [shared-session design](session-design.md) are design evidence, not
  independent implementation validation. Blood reflection, serialization,
  transport, and performance behavior remain unverified. Any external source
  claims should be rechecked during implementation review.

## New testable contract IDs

| ID | Contract |
| --- | --- |
| `AG-DISC-001` | Default discovery returns a deterministic, capability-filtered compact projection with catalog identity, revision, digest, and stable operation IDs without inlining unrequested schemas; a forged requested capability never expands the authorized projection; canonical operation validity remains `SES-DISC-001`. |
| `AG-DISC-002` | Selected-operation inspection expands only requested projections and schema references, enforces item/byte/depth (`max_depth`) limits, and reports an explicit bounded error for an oversized entry; a cursor replayed with another projection, identity, or limit is rejected. |
| `AG-DISC-003` | A retained `since` request with matching catalog ID/digest returns an applicable add/change/remove delta; another catalog, digest, or expired base returns `catalog.revision_unavailable` and never guesses a rename. |
| `AG-DISC-004` | CLI `--json` and JSON-RPC produce equivalent compact presentation data, pagination cursors, errors, and catalog metadata; transport/schema authority remains `SES-CATALOG-013`. |
| `AG-READ-001` | `state.inspect` returns only requested objects/paths and reports one consistent target revision or observation watermark across all pages; snapshot consistency remains `SES-READ-003`. |
| `AG-READ-002` | In `state.inspect`, a redacted field, unavailable field, and omitted field remain distinguishable; an unauthorized read cannot infer hidden schema or values. Compare historical values and authorized transaction expansion using the [scoped history fixture](#scoped-history-fixture). |
| `AG-READ-003` | A collection read paginates by a cursor bound to target, snapshot/observation identity, paths, projection, limits, catalog digest, and authorization, and returns read.snapshot_expired rather than mixing pages after the watermark expires; mismatched or unauthorized cursor reuse rejects without revealing hidden projection metadata. Apply the [scoped history fixture](#scoped-history-fixture) to committed edits with the history-specific retention result. |
| `AG-READ-004` | An exact live read either returns its retained immutable observation or returns read.snapshot_expired/stale for the complete epoch/incarnation/sequence/tick/phase/safe-point binding; no silent substitution. State-dependent mutation preconditions remain SES-OBS-017. |

## Open choices

The exact authored IDL/code generator, catalog retention duration, compression,
transport framing, and numeric byte accounting remain open pending Blood and
target measurements. Implementations should first prove deterministic ordering,
redaction, schema compatibility, and page/delta behavior with an in-process
transport; do not make token counts or a particular CLI parser a protocol
guarantee.
