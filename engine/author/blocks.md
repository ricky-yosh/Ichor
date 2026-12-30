# Upload and recover source blocks

The [project service](../../backend/session.blood) holds the database lock.
Use its normal CLI or JSON-RPC connection with an unrestricted edit grant.
Discover the four `author.block.*` operations with `control.discover`. Pass
JSON through stdin to keep tokens and data out of process arguments.

1. Call `author.block.begin` with `project_id`, decoded `size` from 1 to
   1,048,576 bytes and `digest`, the 64 lowercase hexadecimal digits of
   the source bytes' SHA-256. Keep the returned `token` private.
2. Call `author.block.append` with `project_id`, `token`, byte `offset` and
   `hex`. Start at zero. Send 1 to 262,144 decoded bytes per request.
   Continue from the returned `received` count. Repeating bytes entirely
   within the received range is safe if they match. Gaps, changed bytes,
   partial overlaps and overruns fail with `block.offset`.
3. Call `author.block.finish` with `project_id` and `token`. A short stream
   returns `block.incomplete`. A digest mismatch returns `block.digest`.
   Successful completion verifies and installs both copies, then returns
   the block's digest and size. The saved source is still unchanged.
4. Include `{"op":"source.block","index":0,"token":"…"}` in the reviewed
   source edit. Each index appends a block or replaces that slot. The
   [source transaction](transaction.blood) publishes the ordered manifest.
   Use `author.block.cancel` with `project_id` and `token` to release the
   upload once finished with it. Cancellation leaves installed data intact.

The service binds an upload to the project, writer, profile and current
grant. It rechecks access on each call. Partial bytes stay in memory.
Tokens expire 15 minutes after creation or when the service stops. After
losing an edit reply, reconcile the edit's receipt before resubmitting.
Only a committed manifest establishes what the source uses.

The service allows eight active uploads per writer and 32 per session,
including finished tokens. The private directory holds up to 256 retained
files, normally 128 distinct blocks and their backups. Under pressure the
service checks current manifests, retained history and live uploads before
reclaiming verified orphan pairs. If no pair can be safely reclaimed,
the request fails with `block.limit`.

## Recovery

Keep the [closed database](../../storage/README.md) and its sibling
`<database>.blocks` directory together when making an independent backup.
Stop the service first. Copy the full directory, including the retained
blocks and their `.backup` files. Preserve its owner and 0700 directory
and 0600 file modes. Avoid symlinks and hard links. A leftover `.install`
is scratch and cannot become a source on restart.

If a referenced block is missing or corrupt, inspect the affected source
and use `author.source.repair` with the project ID, asset ID, source revision
and block index under an authorized edit and build grant. Repair verifies
the backup's size and digest before replacing the affected file. It leaves
newer transactions intact. A missing or damaged backup stops repair. Both
copies are on the same volume, so keep the independent backup separately.

## Verification

For [AUTHOR-002](../../docs/architecture/tooling/authoring/README.md#two-writers-and-a-restart),
run the native tests and the process tests with a matching CLI and service.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test engine/author/blocks_tests.blood --engine native --timeout 600
BLOOD_NO_VERDICT_CACHE=1 blood test integration/author_blocks_tests.blood --engine native --timeout 600
```

These tests cover staging, immutable storage, interruption after installation,
reopening with an unchanged database and verified local repair. Publication,
reversal, migration, cooking and export need separate source workflow checks.
