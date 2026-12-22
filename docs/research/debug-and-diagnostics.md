# Debug CLI and Copy Diagnostics

**Research · Both workflows are unverified.** Use the
[agreed development boundary](../decisions-made/engine-control.md) for test
setup. Give ordinary users a small [local report](../architecture/tooling/copy-diagnostics.md)
they can read before sharing. Neither needs a GUI first.

## How should a test reach the failure?

| Route | Where it earns its place | Cost and evidence limit |
| --- | --- | --- |
| Seed through normal APIs | Default for valid data. Generate bounded batches from a recipe and seed. [Playwright](https://github.com/microsoft/playwright/blob/dcbcc870499b8c4f05da35d9a52cc9c930cc5b7a/docs/src/api-testing-js.md#L175-L219) creates the prerequisite via API before checking it in the UI. | Repeated validation takes time but exercises real writes. If a later batch fails, discard the entire scratch target. |
| Import a synthetic fixture | When setup dominates repeated runs, compare a versioned, hash-checked fixture loaded into a clean copy against the seeded baseline. Reject incompatible schemas or missing dependencies. | Faster startup needs measurement. It proves nothing about skipped edits. [Django](https://github.com/django/django/blob/56b3b1bf02099ec86c6a4ef7ed17dd674689cedd/docs/topics/db/fixtures.txt#L116-L127) illustrates the risk by loading fixtures without model save methods. |
| Named fault | Use only for otherwise unreachable failures. [SQLite's test filesystem](https://github.com/sqlite/sqlite/blob/78a3a3bfe7aaedced579e98c0547c423392986a0/src/test_vfs.c#L253-L271) counts injected hits. Start with one precommit failure. | A hook can change behavior. Require an unarmed control. For a [stale live handle](../architecture/runtime/ecs-design.md#testable-contracts), destroy the object and submit the old handle with fresh observation guards. Never corrupt the identity table. |

**Ichor.** In the [scene-edit pilot](../architecture/tooling/scene-edit-verification.md#one-trial),
arm one precommit fault through Debug, then apply a valid pair through
the normal CLI. Repeat setup during shrinking. For the separate
[large-scene import](../architecture/tooling/copy-diagnostics.md#failed-import),
compare setup time and check semantic digests match before adopting a second
fixture format. Run [release rejection](../architecture/tooling/session-design.md#release-rejection)
against the backend directly.

## What belongs in an issue?

- [Godot](https://github.com/godotengine/godot-docs/blob/a272665d44635ec24da0d73835198b3273c58053/tutorials/scripting/logging.rst#L47-L79)
  rotates desktop logs per session and documents flush differences. That
  preserves context across launches but leaves a noisy run unbounded by
  count alone. Prefer [size and backup limits](https://github.com/python/cpython/blob/0a7b594a249cfdc23d17544d2faea0ee1c84b37b/Doc/library/logging.handlers.rst#L320-L330)
  plus expiry. A trial budget of two 256 KiB files, seven days and 8 KiB of
  text would expose how quickly a burst crowds out the previous failure.
- Terminal errors alone miss interrupted work. A start record adds some
  write cost but lets support identify the last unfinished import. Avoid
  per-frame events and full transcripts. Neither proves the cause of a crash.
- Keep the [error code stable](https://github.com/microsoft/api-guidelines/blob/1c58ca7f1eb51768cb4e21facd6ce0154ee4db64/azure/Guidelines.md#L322-L330)
  across wording changes. [OWASP](https://github.com/OWASP/CheatSheetSeries/blob/4d7a5dbd3868a5b3155194461b2a421e5ce69d1f/cheatsheets/Logging_Cheat_Sheet.md#L182-L210)
  flags source, credentials and paths. A small allowed vocabulary also
  protects the on-disk record before anyone requests a report.
- [Firefox](https://github.com/mozilla-firefox/firefox/blob/fe174cf273ba9ec243633da2d4f32cebae81fdbd/toolkit/content/aboutSupport.js#L1836-L1869)
  copies formatted and plain support data. Start with plain text alone.
  A [support archive](https://github.com/replicatedhq/troubleshoot.sh/blob/8f9393a4d4f7c5dcec7a51bbdeb95b6835a1c684/docs/support-bundle/collecting.md#L25-L42)
  can preserve more context but takes more effort to inspect. Defer until
  a triage case needs it, then require separate consent and preview of
  every allowlisted member. No raw log attachment or automatic upload.

## Campaign GM comparison only

Generate 10,000 synthetic NPCs, linked notes and a map from a fixed seed.
On a disposable copy, pause approved Live A and stage private Next B. Have
the test harness simulate disk full once before a normal Save commits.
Restart the CLI and export the save phase, error and failing build. Require
zero planted GM notes, unpublished text, map bytes or paths in the local
records, preview and output.

Check every player message and frame through failure and export. Live A
must hold and Next B stay private. Separately restart the owner.
[Presenter](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/aad8acafb94333c4c14e9f3c5971f911448b8ca5/docs/architecture/presenter.md#serialized-transitions)
requires a safety blank and fresh Start. Export again while blank. Verify
the [J1.3 precommit case](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/aad8acafb94333c4c14e9f3c5971f911448b8ca5/docs/architecture/journeys.md#j1-save-and-reopen)
by comparing the reopened data, head and assets and checking for no
[success receipt](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/aad8acafb94333c4c14e9f3c5971f911448b8ca5/docs/architecture/save.md#commit-protocol).
[Physical projector evidence](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/aad8acafb94333c4c14e9f3c5971f911448b8ca5/docs/architecture/display.md)
is separate. The scale and report are proposals for comparison only.

## Recording policy

The [Ichor recording policy](../architecture/tooling/copy-diagnostics.md#recording-policy)
remains open.
Enabling minimal local records by default can capture a first failure.
Opt-in avoids writing records before consent but may require reproducing
the problem. Defer fixture archives and extra fault names until needed.
Next → [Checks by milestone](../architecture/tooling/agent-contract-map.md#control-fixtures-by-profile).
