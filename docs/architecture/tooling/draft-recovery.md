# Recover an unsaved draft privately

[Owner approval](../../decisions-made/editor-workspaces.md#owner-clarifications) · [Current limits](../../design/audit/workspace.md#what-survives-a-process-exit) · [Test cases](#kill-and-reopen)

Recover unfinished work after process loss. Never apply, publish, resend
or replace in-progress work on restoration. These are reversible custody
rules for M6. Qualify protection, failure recovery and cost on each claimed
host before offering it. They select no new store or service.

## Checkpoint locally

- Register each editor’s minimal versioned **draft** projection. Start with
  Inspector edits, including invalid text such as `14.`, text accepted
  from the IME, caret and selection. Extend through [each authoring tool](authoring/README.md#keep-unfinished-work-in-rune)
  with bounded editable deltas and dependencies, including unfinished
  geometry, strokes, shot timing and score edits. Require a separate round trip per kind. This
  cannot replace an explicitly [saved music draft](../../../engine/audio/README.md).
  Mark each kind unavailable until its own protection and round trip pass.
- Scope by authenticated principal, writer, trusted service identity,
  client profile and project lineage. Use opaque scope, never a path or
  display name. Bind scene, editor, draft ID and monotonic version, target
  ID and generation, property, schema, base revision and relevant content,
  catalog and dependency identities. Keep only the inputs needed to
  reconstruct and compare that edit. No ambient form scrape, keystroke
  history, provisional composition, recordings, imported files, secret or
  path fields, grants, endpoints, command bodies or trial state.
- Use device-private protected storage outside the project, profiles,
  layout backups, templates, packages and sync. Require owner-only access,
  confidentiality and integrity even for names, temporary files and
  recovery metadata. Exclude it from logs, [reports](copy-diagnostics.md),
  prompts, clipboard, telemetry and evidence. No plaintext fallback.
- Replace a complete checkpoint atomically at the end of a gesture or
  field change. Coalesce continuous typing for at most one second before
  scheduling a write. Show the **last durable** version and lag. Flush
  before confirming Keep. A kill may lose newer input. Bound bytes per
  draft and profile. On quota, unsupported input, missing protection or
  failed sync, keep the working draft, report the gap and block silent
  close. Never evict another unsaved draft. Quarantine damaged or newer
  data without executing or overwriting it. Recover a previous complete
  record only if its integrity and eligibility are independently known.
- Serialize writers per draft. Reject a stale epoch or competing owner.
  Replace prior versions after durable publication. Retain the last one
  for Later until resolution or access loss. Give the owner a private
  review and discard route. Durably invalidate before confirming discard,
  resolution, sign-out or principal change. On read revocation remove
  working copies and render stored copies irrecoverable to the client.
  Fence delayed writers and finish interrupted cleanup before reads.
  If cleanup fails, deny access and retry cleanup. Test protected key
  retirement or equivalent on the host, including old backups. File
  replacement alone cannot demonstrate erasure.

## Offer recovery

A switch or ordinary [native Close](canvas-layout.md#docking-tabbing-floating-and-pinning)
keeps the live editor. On exit offer Keep editing, reviewed Apply, explicit
Discard or **Keep privately** after successful checkpoint. Session shutdown
has its own review. Wait for a pending submission before orderly exit.
If the outcome remains unknown, allow ordinary exit after explicit Keep
protects the marker and any newer text. Otherwise stay open and report
the failure. Do not end the shared session with an unresolved submission.
A voluntary sign-out or identity switch warns before purging private work.
Revocation never waits for confirmation.

1. Reauthenticate and fetch a fresh authorized projection. Expose no
   draft, hint, count or accessibility node to another scope, while
   disconnected or before validation. Keep other projects sealed. Do not
   treat a transport outage as a grant. A new incarnation requires
   explicit confirmation. Discard volatile bindings, reviews and cursors.
2. Offer **Resume**, **Later** or **Discard** without taking focus.
   Resume into the same compatible editor or a new local draft after
   confirming a destination. Never overwrite a different draft. On
   changed inputs, [compare and replan](inspector-continuity.md#resolve-the-exact-change).
   On write loss retain only readable comparison. A deleted, recreated
   or incompatible target cannot accept a restore. Permit private review
   only with continuing authorization. Require a fresh review for any write.

## If Apply was in flight

Before dispatch of a recoverable Apply, durably bind its scoped retry key
to the exact draft version, method, request digest and required writer,
target and delegation identities. Keep a separate protected outcome marker
even if typing continues. If this fails, stop before sending. Do not
create a replay queue. After restart use the [original authorized lookup](client-authority.md#writers-and-retries),
e.g. `transaction.get` for a project edit. Check the returned transaction,
revision and scope against the original association. A key or matching
visible value alone cannot establish which text was sent. Require a
trusted one-to-one association, including key uniqueness for this writer.
Never retire on a guessed match or use a stored marker as permission.

A confirmed matching commit retires **only** that submitted version.
Preserve later input for fresh comparison. **Discard** clears local input
without cancelling a submission or erasing its unresolved marker. A
definitive refusal leaves any retained draft editable. A missing, expired,
mismatched or inaccessible result stays unknown, even after a crash
between recording and sending. Block resubmission and reconcile with
authorized history. Explicit dismissal cannot imply success or
authorize a retry. Never replay a volatile action
into another session. Apply the same privacy and cleanup rules to markers.
If read access is revoked purge protected details. Do not report success.

## Kill and reopen

Use disposable synthetic data, two writers and two projects with matching
labels. Observe the disk, process and service independently.

1. **GUI-LAYOUT-009/013** · Kill before and after durable replacement,
   during IME, on exit and after Later. Check exact last complete input,
   caret and identity, no preedit leak or automatic activation. Exercise
   full disk, store denial, corruption, concurrent opens, stale writes and
   interrupted discard. Restart twice. Verify explicit Keep and cancellation.
2. **GUI-LAYOUT-011/012 and GUI-EVENT-008** · Switch profiles, revoke
   read versus write, expire access while offline, reconnect, and recreate
   the target. Check protected files and first pixels and semantics.
   Search for synthetic markers in every excluded destination, including
   rotated diagnostics, export and packaged game. Require zero disclosures.
   Try old backups after cleanup and verify no usable key or draft returns.
3. **GUI-EVENT-006 and GUI-UX-002** · Kill before send, after server
   commit before reply and during receipt cleanup. Race later typing and
   another CLI writer, then restart each process independently. Test
   ordinary exit with Keep while unresolved, discarding only the draft,
   an expired key, a denied receipt and an incompatible catalog. Compare
   [a later save and all three outcomes](canvas-events.md#lost-response-then-conflict)
   against the current projection. Inspect receipts, revisions,
   history and drafts. Require at most one original commit and zero new
   mutations from recovery. Only a new reviewed intent can change data.
