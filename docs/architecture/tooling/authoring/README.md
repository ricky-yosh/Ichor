# Edit a source and use it in play

[Approved scope](../../../decisions-made/asset-authoring.md) · [Headless authoring](../agent-authoring.md) · [Storage](../../../decisions-made/native-storage-and-ui.md#project-persistence) · [Acceptance](#two-writers-and-a-restart)

**Proposed contracts.** Keep an edit usable after the viewport closes.
A creator must be able to inspect the change, cancel or commit it, reopen
and revise its source, then identify exactly which version a game uses.

[Terrain](terrain.md) · [3D mesh](mesh.md) and [S05](mesh.md#scene-to-mesh-and-back) · [Sprites](sprite.md) · [Texture paint](texture.md) · [Cinematics](cinematics.md) · [Play both projects](../../game-development-workflows.md#authoring-journeys)

## One edit through two clients

Start with the [regular CLI and service](../agent-contract-map.md#first-headless-edit).
Rune later uses the same discoverable, versioned JSON-RPC operations for
reads, previews, edits and jobs. Keep drawing, picking against a pinned
scene, simulation and mixing in the engine. Send bounded tool inputs and
inspectable results. Never stream per-frame commands or rely on Debug.

1. **Inspect.** Return a permitted projection of the stable project, asset
   and placement IDs, project and source revisions, dependency digests,
   observed `ContentGeneration`, schema versions, constraints and uses.
   Distinguish editing a shared source, forking for one use and changing a
   placement. Require explicit scope. If the service cannot validate the
   whole effect within that scope, refuse without revealing hidden users.
2. **Draft and plan.** Local input, tool settings, selection and unfinished
   text stay private. A stroke, topology edit or timeline gesture produces
   one semantic command or ordered group. Pin units, algorithm version,
   ordered samples, affected IDs and any view or time basis. The service
   computes a [side-effect-free plan](../agent-authoring.md#plan-validate-and-commit)
   with changed ranges, dependency impact, diagnostics, cost bounds and
   digest. Reject malformed, nonfinite, ambiguous or excessive input.
   Preview under a private identity. Discard late previews. Neither
   navigation nor a preview changes the saved source or a live world.
3. **Apply.** Submit the reviewed payload and digest with a scoped retry
   key. Direct authorized callers may submit the equivalent typed edit
   without GUI review. Recheck revisions, generation, schema, rights,
   capabilities and any delegation down to targets and fields. Validate
   the entire proposed source, references and inverse. Allocate IDs only
   at commit. Publish state, revision, event and receipt together under
   the service's project lock and bsqlite transaction. Return the
   transaction, new versions, ID mapping and authorized change cursor.
4. **Resolve.** Cancel before submission drops only the draft. Once sent,
   leaving a workspace or losing a reply says nothing about commitment.
   Reconcile the [original writer, key and payload](../client-authority.md#writers-and-retries)
   before retry. A stale plan needs a fresh authorized read, explicit
   replan and new intent. Show the conflict beside the preserved draft.
   Losing write access blocks submission. On loss of read access purge
   protected drafts, caches and queued results.
   A played proposal still needs [explicit acceptance](../playable-previews.md#finish-the-trial).

Use [one typed batch](../agent-authoring.md#cli-and-json-rpc-examples)
per project gesture. Discover each command variant, required fields,
units and limits with `control.discover`. In the CLI and RPC fixtures,
compare the normalized command list, digest, temporary IDs, impact and
diagnostics on the same starting snapshot. Change just a unit, schema
version or selected element after planning. The old digest must fail.
Check JSON stdout, failure status and error data independently of Rune.
With restricted reads, [withhold hidden counts and cursor gaps](../client-authority.md#when-the-occurrence-itself-is-private).

[Godot distinguishes scene history from external resource edits](https://docs.godotengine.org/en/stable/classes/class_editorundoredomanager.html).
In a shared project, name the target and transaction explicitly. Undo and
Redo are [authorized compensating edits](../session-design.md#concurrent-edits-undo-and-redo)
with new revisions. Preserve unrelated edits. Reject expired inverses,
changed dependencies and recreated identities. Never rewind an external
job, published generation, running world or player save.

## Large inputs and recovery

Respect the current [1 MiB encoded request](../../../../engine/cli/main.blood)
and [128 MiB database limit](../../../../storage/README.md). Page reads.
Prefer compact commands computed over existing source. For large imports
and edits, propose immutable blocks in service-owned private storage and
a versioned manifest rooted in the bsqlite snapshot. This costs retention
and recovery work but avoids copying a world or painting into every request.

- Stage bounded chunks through typed requests. Bind uploads to principal,
  writer, project, purpose, expected size, expiry and digest. Check access
  and quotas on every call. Reject gaps, contradictory repeats, untrusted
  paths, excessive decoded dimensions and hash mismatches. Staging cannot
  adopt a source or authorize a read by digest.
- Validate and durably install complete blocks before publishing references.
  Check remaining snapshot space, temporary space and inverse retention.
  On refusal, cancellation or crash before commit the prior root wins.
  Reopen an uncertain result under lock and check the original receipt
  before further mutation. Never infer success from staged bytes.
- Verify referenced blocks on recovery. Missing or corrupt data must stop
  affected edits and current export with a repair diagnostic. Restore a
  verified matching block from backup without reverting newer transactions.
  Back up the closed snapshot with its reachable blocks. Reclaim orphans
  only after checking active staging, snapshots, retained inverses, jobs
  and reader leases.

## From save to play

The source owner retains editable data, schema, stable subobject IDs,
upstream bytes or immutable references, tool and operation versions,
settings, dependencies, attribution and rights. Follow the
[content migration rules](../../delivery/content-design.md#proposed-contracts).
External changes and generated candidates require validation and explicit
adoption. A same-project edit can bind a **source choice** atomically.
A [product reference](../agent-authoring.md#source-choices-and-product-references)
must already exist in the observed generation. For separate targets
publish first, then reread and review the binding.

[Unity tracks importer settings and discovered dependencies](https://docs.unity3d.com/6000.0/Documentation/Manual/AssetDatabaseRefreshing.html).
[Unreal cooks for a specific target](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine).
For Ichor, show **saved revision → cook job → published generation →
world pin** separately. Rescan before cache lookup. Rebuild affected
products and dependants. Compare a clean cook under the same inputs.
Failure or cancellation before publication leaves saved work editable
and the previous publication usable. Reject stale completions. Publish the validated set
together. Worlds adopt explicitly at a safe point or restart. In-flight
consumers keep their [leases](../../simulation/integration-workflow.md#missing-end-to-end-checks).

## Two writers and a restart

These are future checks. Use fresh copies for each fault. Retain separate
backend and real CLI observations. Repeat with each workflow’s own source
and with Rune at M6. A rejection must leave the immediately preceding
source, revision, retained events, undo history, publication and world
untouched by that request.

- `AUTHOR-001` — M3. In `source-edit-v1` two authorized writers inspect
  one shared asset and two placements at revision N by CLI and direct RPC.
  Plan competing renames of the same asset to Port and Starboard.
  Cancel one plan, then race fresh submissions. Require one N+1 receipt
  and one `conflict.stale_revision`. Both placements retain the asset ID.
  Interrupt before commit and after commit before reply. Reopen to the
  original or exactly one committed edit respectively. Retry the committed
  key after cursor expiry. Require the same receipt, deny a revoked reader
  and return `idempotency.reused` for changed payloads. An expired key
  yields `outcome.unknown` without executing.
  Undo and Redo as the winner to N+2 and N+3. Reject a partial grant and
  conflicting reversal. Compare authorized projections and hidden changes
  under [client authority](../client-authority.md).
- `AUTHOR-002` — M4. In `source-recovery-v1` save two 640 KiB blocks
  filled with bytes 0 and 1 respectively. Replace only the latter with 2s.
  Reject an oversized single request, a truncated upload, another writer's
  staging token and a wrong digest. Interrupt after block
  installation and after root publication. Require complete old or new
  bytes after reopen, including Undo and Redo with caches empty.
  Lose a referenced block and recover the matching backup. Migrate a
  copy with an unknown optional field and require its identity and value
  to survive. An unknown required field must block migration unchanged.
  Race a recook with a newer edit, fail one dependency and revoke rights.
  Win a cancel race before publication, then lose it after commit.
  Require cancellation only for the first.
  Verify [publication and export](../../delivery/asset-workflow.md#added-end-to-end-assertions)
  against the exact source, catalog and notices. Require no mixed set,
  silent fallback or replacement of the prior package.

## Keep unfinished work in Rune

At M6 run the [workspace checks](../workspace-witnesses.md#split-move-and-switch)
with each tool’s **unapplied** input. Use a terrain stroke across a seam,
the selected mesh patch and Scene text, a masked cel move, a texture
stroke or a proposed shot cut. Compare focus, selection, source identity,
base revision, draft and preview across a tab move, hide, workspace
switch, [detach and return](../workspace-witnesses.md#detach-and-recover).
Test after the gesture has ended. Test cancellation or suspension during
a gesture separately under each tool’s rules.

Require exact resumption on a match. Reconnect and race a CLI edit while
away. Keep authorized input for comparison and reject stale Apply. Exercise
read denial separately. Follow the [shared commit rules](#one-edit-through-two-clients).
Report each tool independently. Neither the common controls nor a successful
Scene–Mesh round trip qualify the others.

Repeat with [private crash recovery](../draft-recovery.md#kill-and-reopen)
for each completed but unapplied gesture. Compare the exact last protected
tool input with the service’s unchanged source. Verify a missing dependency,
changed topology or revoked source cannot silently redirect or publish it.
Measure checkpoint bytes, latency and UI stalls on large strokes separately.

## How to check a workflow

Keep [scene edit atomicity](../scene-edit-verification.md) as the pilot.
For each workflow run one model with `blood test` and version-matched,
test-only `pkg/verify`. Generate inspect, draft, plan, cancel, commit,
retry, reverse, publish and adopt actions. Interleave a second writer,
revocation and restart. After each step compare source, revisions, rights,
published products and world pins to independent expected values. Keep
the real CLI, typed RPC, disk, renderer and package checks at their
boundaries. Exclude verification code, faults and traces from release.

Register inputs, limits, tolerances and budgets [before measurement](../../performance-design.md).
Run a small exact case, the declared load and one over-limit refusal.
Check bounded memory, cancellation during heavy work and responsiveness
to an unrelated read. Measure the service, CLI and Rune separately.
Retain [failure evidence](../../../../PROGRESS/evidence.md#reproduce-a-failure)
including original and minimized actions, command, pinned versions and
replay token or witness. Report drift, missing coverage and skipped cases.
Physical displays, device audio, power loss and extensive benchmarks
remain [manual QA](../../../../tools/platform/README.md#manual-beta-checks).
