# Copy Diagnostics

**Proposed app and backend checks.** The beta has [regular CLI cases](../../../integration/support_tests.blood)
and a Rune [Support report](../../../editor/support.blood) with **Copy reviewed report**.
See [SUPPORT-002](../../../PROGRESS/matrix.md#support-002) for the separate
surfaces and remaining clipboard checks. The full requirement includes
local export without Debug, an open project or network. The beta cases
use an authorized service. Shipped games have a separate [release policy question](../game-development-workflows.md#product-capabilities-surfaced-by-the-traces).

## Recording policy

**Open.** Choose the local recording default and retention limits for the
app profile before qualification. See the [tradeoffs](../../research/debug-and-diagnostics.md#recording-policy).
Pin those settings in the fixture. Run recovery with recording enabled.
The user's decision to export a report is separate from local recording.

## What survives restart

For selected operations, record start and outcome locally. Allow only the
schema version, emitting component and public build ID, run-local operation
number, known operation and phase, outcome and stable error ID. The catalog's
`error.data.code` or terminal job code identifies a failure class across
retries and translations. A request ID identifies only one exchange.
Validate fields at the source and again on read. Map unknown values to
fixed categories. Never pass through caller strings.

The backend identifies the executable once per report with the same SHA-256
digest it uses for replay. Retained records keep the original digest across
upgrades. Older records and runs without a readable executable show
`unavailable`. The report never includes the executable path.

Keep records outside project files. Scope reads to the authorized local user
and context, including after restart. Exclude source, assets, names, paths,
secrets, arguments, IDs supplied by clients, exception text, stacks and dumps
before buffering or writing. Never collect stdout, [edit history](agent-discovery.md#committed-edit-lookup),
[debug artifacts](agent-debug.md#diagnostics-and-profiling), verification
traces, action tapes, replay tokens or [private draft recovery data](draft-recovery.md) here.

Bound records, total bytes, file count, age and report size by profile.
Rotate oldest first. Keep expiry metadata local and enforce expiry on
startup and before reads. Flush terminal failures promptly when possible.
Logging failure cannot change the operation's outcome. After a crash, recover
complete records, discard torn tails and flag gaps or unavailable data.
A start without an outcome means **unknown**, even if it was the last entry.

## What the user shares

The backend returns a bounded text snapshot for manual pasting into a GitHub
issue. In the [regular CLI](agent-interface.md#contract-conventions) request
`diagnostics.report` with `{"previous":true}` for the previous run.
Machine mode wraps the text in JSON. Bind an opaque local reference to
these exact bytes and the caller's scope. Keep the reference out of the
report. Save locally on explicit request.
The GUI previews the same snapshot and copies plain text on confirmation.
Recheck access on retrieval, save and copy. Refuse expired or revoked
references and require a fresh preview. Never regenerate silently, upload,
open an issue or attach files.

An illustrative report uses a sample build and error code.

```text
Ichor backend SHA-256 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
Ichor backend build 0.1.0 | previous run | operation 7
asset.import | dependency_scan | failed | import.scan_failed
Coverage incomplete | damaged final record skipped
```

## Failed import

Import a synthetic asset into a disposable M4 project. Use a fixed seed to
place it across a large scene (for example a 100 × 100 grid). This exercises
many references with one failing job, without setting a performance target.
Change the source and use [Debug](agent-debug.md#disposable-test-setup)
to fail its next dependency scan. Reimport via the normal CLI and wait for
terminal failure. Check [CONTENT-023](../delivery/content-design.md)
for no cache hit or publication and a historical last-good product. Restart
and compare the operation, code and **original build** with private job
evidence. Repeat with a newer reader supporting that schema. Report an
unsupported schema as unavailable. Never substitute the reader's build.

## Acceptance

| ID | Proposed check |
| --- | --- |
| `SUPPORT-001` | Exercise [local retention](#what-survives-restart) across rotation, expiry, clean restart and a kill during a later write. Recover a known flushed failure within budget. Require unknown for an interrupted operation, no expired entries and no overrun. Simulate full or unwritable storage and require the original result plus explicit diagnostic loss. |
| `SUPPORT-002` | M3 runs [preview and export](#what-the-user-shares) without Debug. Compare CLI text, decoded JSON text and saved bytes for one frozen snapshot while new events arrive. M6 requires identical GUI preview and copied text. Cancel preserves the clipboard. Deny expired and revoked references. Require no unintended writes or outbound transfers. Plant private markers in paths, source, asset metadata, unsaved drafts, recovery markers and errors. Inspect buffers, rotated logs and outputs for allowed fields and values only. |

Next → [Matrix](../../../PROGRESS/matrix.md#cap-support--local-app-diagnostics-and-support-reports)
· [Profile checks](agent-contract-map.md#control-fixtures-by-profile)
· [Alternatives and open decisions](../../research/debug-and-diagnostics.md)
