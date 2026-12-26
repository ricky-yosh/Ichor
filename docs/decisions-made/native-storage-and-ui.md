# Use Blood's embedded database and native editor toolkit

**Agreed 22 December 2026.** This selects the database and editor toolkit
for the [shared backend](engine-control.md). Target qualification and
the editor's final appearance remain separate decisions.

## Project persistence

The backend owns the project database. Use
[Blood's bsqlite](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/bsqlite)
from the [pinned toolchain](../research/blood-setup.md) in place of Turso.
It implements SQLite transactions in Blood. No hosted database, account,
network service or external SQLite binding is required.

Use bound values in a versioned snapshot table. Restrict SQL to the
[release's supported subset](https://github.com/anomalyco/blood/blob/v0.0.23/pkg/bsqlite/README.md#file-format-and-sql-support).
Use the keyed constructors with fresh OS randomness when opening untrusted
data. The default constructors use a fixed zero hash key. Keep the
database and any journal together in a private local directory. Publish
only a closed database with no outstanding sidecars. The CLI and editor
go through the backend, including for reads. They must never open a second
write path to the store.

Publish the authored state, revision, retained event and retry receipt
in one transaction. If the commit result is uncertain, reopen and reconcile
the original key before any new attempt. Test both sides of interruption
and inspect the recovered state through normal clients. Preserve the
[session checks](../architecture/tooling/session-design.md#testable-contract-ids),
especially SES-ATOMIC-019 and SES-RETRY-006. A database transaction
cannot roll back a completed external job.

This choice covers the local project authority. It leaves distribution
formats, gameplay save policy, private workspace preferences and the
compiler's own store independent. Revisit the storage layout if measured
project sizes, recovery time or write amplification exceed approved budgets.

## Editor

Use Blood's [native UI](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/ui)
and [application host](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/ui/app).
In Ichor, Rune refers to these packages, named `ui` and `ui.app` in the
release. Only the desktop apps depend on
[`ui.desktop`](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/ui/desktop)
for native file and folder selection. Keep typed paths available on
hosts without a native dialog. The editor needs no separate Rune checkout
or Rust bridge.

**24 December 2026.** The future [editor UI foundation](../architecture/tooling/frontend-integration.md#editor-ui-foundation)
requires semantic tokens and customizable reusable primitives across
workspaces. The [workspace decision](editor-workspaces.md) fixes the interaction boundaries.
The UI pass still has to qualify controls and appearance.

Keep focus, drafts, camera and layout in the editor. Submit operations
through the same authorized JSON-RPC interface as the CLI. This lets
headless builds omit the window toolkit. Test command parity and recovery
against the real session. Check native windows, clipboard, accessibility
and monitor changes on each claimed device under the
[frontend contract](../architecture/tooling/frontend-integration.md).
