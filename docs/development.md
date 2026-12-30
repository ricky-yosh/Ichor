# Developing Ichor

Check shared changes in [both example games](examples/editable-games.md).

## Build

Read [host setup](research/blood-setup.md) and `~/.blood/default/share/skill/SKILL.md`.
For a standard install, run `export PATH="$HOME/.blood/bin:$PATH"` and confirm
[Blood 0.0.26](../workspace.blood) with `blood --version`. From the root run
`blood pkg fetch` with [package.lock](../package.lock). Choose a [build mode](../tools/ci/README.md#reproduce-locally)
and try the [headless starter](getting-started.md#start-a-project).
The engine renders in software and mixes audio offline.

Use the same compiler for Ichor and authored games. The [game source
reader](../engine/gamecode/source.blood) requires the exact generated
manifest. Preserve authored files and regenerate the trusted manifest from
the current template before rebuilding an older project. Recheck build,
content and replay identities. Never relabel an existing binary or recording.

- Linux x86-64 uses Clang and LLD for headless and terminal work.
  The [Rune diagnostic](../tools/ci/README.md#linux-desktop-blocker) also needs
  native graphics and text libraries. Only headless tools are packaged on Linux.
- macOS 15+ arm64 uses Xcode Command Line Tools, Metal for Rune smoke tests and `afplay` for sound.
  Use [Blood's native UI](decisions-made/native-storage-and-ui.md#editor) for the editor and player.
- [Local packages](../engine/delivery/README.md) target the build host. Use authorized
  [scene license and notice values](getting-started.md#package-and-install-locally).

## Change code

Follow nearby idioms and formatting. The pinned CLI has no formatter.
Use `blood guide language` and `blood guide style` offline. Parameters borrow
by default, `mut` borrows exclusively and `move` transfers ownership. Respect
view lifetimes. Use typed `needs` and `fails` at service boundaries, `where`
refinements and checked conversions for untrusted inputs. Preserve public
contracts and safety checks. Avoid unrelated refactors and dependencies.

- **Service and clients.** Match [discovery under the caller's grant](getting-started.md#work-with-separate-writers)
  to [dispatch](../backend/session.blood). Keep ordinary entry points in `cmd/`.
  Use a disposable database and Debug grant for [development controls](getting-started.md#inspect-development-behavior)
  in `dev/`. Regular tools reject Debug calls.
- **Scene edits.** Validate the [whole transaction](../engine/scene/transaction.blood)
  against revision, content generation and any plan digest. Refresh and review stale edits.
  For uncertain commits, reopen under lock and check `transaction.get`. Retry only with
  the same request, writer and key. [Undo and redo](architecture/tooling/session-design.md#concurrent-edits-undo-and-redo)
  check rights and conflicts and append a revision.
- **Authoring and play.** Preserve focus, selection, drafts, camera and layout across agent edits.
  Keep per-frame work in the runtime. Pause freezes simulation. A successful Step consumes due
  input once, advances one tick and stays paused. Keep [installed saves](../player/README.md)
  separate from the project.
- **Content.** Keep scene, object and asset IDs stable. Preserve [provenance](examples/import.md),
  rights, generations and hashes through export. Target [Ichor's physics API](decisions-made/physics-backends.md).
  Pin the build, backend, content, seed, fixed clock and ordered inputs for [replay](examples/recordings.md).
  Reject mismatches.

## Generated code and dependencies

Run from the root. Omit `--write` to check generated Blood files.

- After intentional `package.blood` dependency changes, run `blood pkg lock` and review pins and grants.
- For `engine/gamecode/contract.blood`, run `python3 tests/gamecode/sync_sdk.py --write` to refresh `sdk_types.blood`.
- For `templates_*.blood` and `sdk.blood` in that directory, run `python3 tests/gamecode/sync_templates.py --write` to refresh `templates/`.

## Test the change

[Choose tests by risk](architecture/tooling/verification-design.md#choosing-a-test).
Automate regressions for core behavior, data integrity, permissions and player privacy.

- Use sibling `*_tests.blood` files. For scene edits, run
  `blood test engine/scene/transaction_tests.blood --engine native`,
  `blood check engine/scene` and `blood lint engine/scene`. Adjust paths and rebuild affected tools.
- Run seeded `std.Tape` properties with `--engine vm` and host effects separately with `--engine native`.
  Use one independent model per workflow. Explore schedules deterministically and test real contention separately.
  Follow [model-based testing](../AGENTS.md#model-based-testing). Run longer searches and
  [`sh verification/qualify.sh`](../verification/README.md) on demand.
- Exercise [real CLI and JSON-RPC processes](../integration/README.md#selection) and affected external systems.
  With a dev build and local sockets run `blood test integration/ipc_tests.blood --engine native --timeout 600`.
- Run [smoke tests](../editor/README.md#verification) periodically and for affected journeys.
  With a desktop build and Metal on macOS run `python3 editor/smoke.py build/ichord build/ichor --project`
  and `python3 tests/player/smoke.py`. Check [pixels and masks](examples/visual.md) for rendering
  and [running-app comparisons](../PROGRESS/evidence.md#ui-acceptance) for editor changes.
- Follow [CI and release rules](../tools/ci/README.md#when-checks-run). Use verified artifacts for development.
  Keep `evidence.tar` for diagnosis. Report missing display, Metal and [manual checks](../tools/platform/README.md#manual-beta-checks).
  Only matching release tags can publish.
