# Working on Ichor

## First five minutes

1. Read the [README](README.md). Check branch and local edits with `git status --short --branch`.
2. Find the task in the [implementation queue](PROGRESS/queue.md). Trace its contract ID to [code, tests and gaps](PROGRESS/implementation.md) and [local runs](PROGRESS/work.md).
3. Follow [approved decisions](docs/decisions-made/README.md) to [the relevant contracts](PROGRESS/decisions.md#approved-decisions). The [decision queue](docs/architecture/decision-queue.md) holds proposals.
4. For docs alone, use the [record checks](#records-and-generated-files). For Blood, read [host setup](docs/research/blood-setup.md) and `~/.blood/default/share/skill/SKILL.md`.
5. For a standard install, run `export PATH="$HOME/.blood/bin:$PATH"`. Confirm [Blood 0.0.19](workspace.blood) with `blood --version`.
   From the root, run `blood pkg fetch` with [package.lock](package.lock), then a [focused test](#everyday-checks) or [build](#blood-and-builds).

## Beta priorities

Ichor is an agent-native game creation workspace and code-first 2D/3D engine in Blood. While people use the
Rune editor, agents can inspect, edit, build, play and test the same project through the headless CLI.
Prioritize [complete beta workflows](PROGRESS/implementation.md#beta-workflows) from creating or reopening projects through editing scenes, assets
and code to playing, packaging, installing and resuming a save. Check shared designs against both [example games](docs/examples/editable-games.md).
[Milestones](PROGRESS/milestones.md) order evidence. Work can span stages without waiting for device qualification.

## Where to work

| Path | Responsibility |
| --- | --- |
| `engine/` | Shared scene, ECS, simulation, game code, content, rendering, audio, delivery and RPC contracts. |
| `backend/` | Project authority, grants, dispatch, session lifecycle and publication. |
| [storage/](storage/README.md) | Private Blood bsqlite snapshots, transactions and recovery. |
| `cmd/` | Regular CLI, launcher, server and installer entry points. |
| `dev/` | Separate Debug CLI, development service, diagnostics and faults. |
| [editor/](editor/README.md) | Rune authoring client and personal workspace. For UI work, open the relevant [mockup and interaction clip](docs/design/README.md). |
| [player/](player/README.md) | Installed games and separate saves without the project service. |
| [verification/](verification/README.md) | Two-client scene model, process adapter and replay. |
| [integration/](integration/README.md) · `tests/` · `tools/` | Native process checks and host smoke drivers · builds, CI, packaging and qualification. |
| [docs/](docs/architecture/README.md) · [PROGRESS/](PROGRESS/README.md) | Decisions, contracts and walkthroughs · implementation tracking and evidence. |

## Boundaries to preserve

- **Authority.** One service holds the project lock. CLI and editor use its [typed JSON-RPC API](docs/decisions-made/engine-control.md) even for reads. Keep bsqlite behind the service.
  Check discovery with the caller's grant path via `build/ichor --endpoint "$grant" discover edit.apply`.
  Match [dispatch](backend/session.blood) to discovery. Enforce current capabilities and delegated scope server-side on every request.
  Keep grant contents, endpoints, raw diagnostics and private player data out of prompts, shared logs and Git.
- **Transactions.** Validate the whole [scene edit](engine/scene/transaction.blood) against revision, content generation and any plan digest.
  Reject stale or invalid edits without mutation. Refresh and review before reapplying.
  Publish state, revision, event and receipt atomically. If commit is uncertain, reopen under lock and check
  `transaction.get`. Retry with the same request, writer and key. [Undo and redo](docs/architecture/tooling/session-design.md#concurrent-edits-undo-and-redo) check rights and conflicts, then append a revision.
- **Authoring and play.** Preserve focus, selection, drafts, camera and layout across agent edits. Isolate live worlds, runs and
  trials from authored state. Only explicit acceptance commits a trial edit. Keep per-frame work in the runtime.
  Pause freezes simulation. A successful Step consumes due input once, advances one tick and stays paused.
- **Content.** Keep scene, object and asset IDs stable. Preserve [provenance](docs/examples/import.md), rights, generations and hashes through export.
  Target [Ichor's physics API](docs/decisions-made/physics-backends.md). Pin build, backend, content, seed, fixed clock and ordered inputs
  for [replay](docs/examples/recordings.md). Reject mismatches.
- **Trust.** Use `--trust-code` only for trusted projects. Verify an independently supplied release hash and confirm native launch separately.
  Use a disposable database and Debug grant for development controls. Regular tools reject Debug calls.
  Keep debug handlers, test dependencies, verification adapters, faults and traces out of shipped binaries and games.

## Blood and builds

Follow nearby idioms and formatting. The pinned CLI has no formatter. Use `blood guide language` and `blood guide style` offline.
Parameters borrow by default. `mut` borrows exclusively and `move` transfers ownership. Respect view lifetimes.
Use typed `needs` and `fails` at service boundaries, `where` refinements for domain constraints and checked conversions for untrusted inputs.
Reuse focused modules. Preserve safety checks and public contracts. Avoid unneeded abstractions, dependencies and refactors.

[Rune](docs/decisions-made/native-storage-and-ui.md) uses Blood's `ui` and `ui.app`, plus `ui.desktop` for dialogs. No Rust bridge, separate Rune checkout or Turso.
The engine renders in software and mixes audio offline. Use macOS 15+ arm64 with Xcode Command Line Tools
for desktop builds, Metal for Rune smoke tests and `afplay` for sound. Linux x86-64 targets headless and terminal use.
Use Clang and LLD on Linux to avoid the observed GNU ld TLS failure. [Packages](engine/delivery/README.md) target the build host.
[Remote editing, state-preserving hot reload and shipping targets](PROGRESS/implementation.md#remaining-product-work) remain open.

Choose a [build mode](tools/build.sh) from the root. All include the release tools in `build/`.

| Command | Result |
| --- | --- |
| `sh tools/build.sh release` | CLI `ichor`, service `ichord`, installer `ichor-install`. |
| `sh tools/build.sh dev` | Adds `ichord-dev` and `ichor-debug`. |
| `sh tools/build.sh desktop` | Adds `ichor-editor` and `ichor-player`. On macOS, launch the bundles with `open build/Ichor.app` or `open "build/Ichor Player.app"`. |

Try the [headless starter](docs/getting-started.md#start-a-project). Expect the exit at tick eight. Closing the editor leaves the service running.

```sh
game="$(mktemp -d)/Lantern" &&
build/ichor new "$game" --headless &&
build/ichor build "$game" &&
build/ichor play "$game" --actions ddwwdddd
```

To [package locally](docs/getting-started.md#package-and-install-locally), set the scene license and notice to authorized values and run
`build/ichor package "$game" --license "$SCENE_LICENSE" --notice "$SCENE_NOTICE"`.
End the session with `build/ichor close "$game"`.

## Everyday checks

[Choose tests by behavior](docs/architecture/tooling/verification-design.md#choosing-a-test) and risk. Automate regressions for core behavior, data integrity, permissions and player privacy.

- **Unit tests.** Put regressions in sibling `*_tests.blood`. For scene edits run `blood test engine/scene/transaction_tests.blood --engine native`.
  Finish with `blood check engine/scene` and `blood lint engine/scene`. Adjust paths and rebuild affected binaries.
- **Integration.** Test real CLI/JSON-RPC processes and external systems at each affected boundary. With a dev build and
  local sockets run `blood test integration/ipc_tests.blood --engine native --timeout 600`. See [process checks](integration/README.md#selection) for delivery and other suites.
- **Smoke.** Run periodically and for affected journeys. With a desktop build and Metal on macOS run
  `python3 editor/smoke.py build/ichord build/ichor --project` and `python3 tests/player/smoke.py`. Check [pixels and masks](docs/examples/visual.md)
  for rendering changes. Track physical displays, device behavior, power loss and extensive benchmarks as outstanding [manual QA](tools/platform/README.md#manual-beta-checks).

### Model-based testing

Use `blood test` and version-matched, test-only `pkg/verify` in development and CI.
No Tear setup. Read the [comparison](docs/research/blood-verification.md) before proposing another runner.

- Check ranges and round trips with seeded properties. Tests taking a `std.Tape` parameter run on the VM (`--engine vm`) in 0.0.19.
  Put real host effects in separate `--engine native` tests.
- Use one independent model per workflow for transitions and conformance. Explore schedules deterministically and test real contention separately.
- Keep [edit atomicity and stale revisions](docs/architecture/tooling/scene-edit-verification.md) as the pilot. Rerun affected model and integration tests.
  Run longer searches and `sh verification/qualify.sh` on demand.

Keep [failure evidence](PROGRESS/evidence.md#evidence-record) private. Retain original and minimized actions,
seed, replay token or engine-specific witness, first divergence, exact command and pinned versions.
Use `BLOOD_NO_VERDICT_CACHE=1` for replay and qualification. Report missing coverage, skips, refusals and replay drift. Distinguish sampling from proof.

## Records and generated files

Update guides and owner contracts when behavior changes. By ID, keep code, named tests and gaps in
`PROGRESS/implementation.md` and meaningful runs in `PROGRESS/work.md`. A `recorded` mapping cites a possibly partial test.
A `pending` mapping cites a related example and a gap. Neither proves a pass. [Track status separately](PROGRESS/evidence.md#what-a-status-means).
`planned` identifies work. `implemented` requires reviewed code. `verified` also requires complete, retrievable passing evidence for the exact scope.
For `blocked`, name the prerequisite, owner and next step. Keep `fail` visible. Never count skips or deferrals as passes.

- **Dependencies.** After intentional dependency changes in member `package.blood` files, run `blood pkg lock` from the root and review pins and grants.
- **Game code.** In `engine/gamecode/`, `contract.blood` defines `sdk_types.blood`. The `templates_*.blood` literals and `sdk.blood` define `templates/`.
  From the root run `python3 tests/gamecode/sync_sdk.py --write` and `python3 tests/gamecode/sync_templates.py --write`. Omit `--write` to check.
- **Progress.** Owner contracts, [capabilities](PROGRESS/capabilities.json), [gates](PROGRESS/gates.json) and the ledger feed the [matrix](PROGRESS/matrix.md) and queue.
  Run `python3 PROGRESS/tools/implementation.py`, `python3 PROGRESS/tools/render.py --check` and `python3 PROGRESS/tools/queue.py --check`.
  Omit `--check` to regenerate matrix then queue. Never hand-edit generated files.

## Delivery and review

[Blood CI](.github/workflows/blood.yml) runs focused checks on PRs and `dev` pushes. Pushes to `main` and version tags
add compiler probes, full native tests, integrations, replay and [download verification](tools/ci/README.md).
Use verified artifacts for development. Keep `evidence.tar` for diagnosis. Only matching release tags can publish.
Report missing display, Metal and manual checks. Do not restore Projections.

Complete routine work independently without extra review rounds. Fix root causes. Flag consequential decisions and blockers while continuing safe work.
If parallel work helps, prefer Luna for exploration and Astra for implementation.
For significant architecture changes or high-risk work, spawn an independent reviewer using the host's Luna model. Provide the diff, contracts and tests.
If Luna is unavailable, self-review and disclose the gap. Only claim independent review when it happened.

Preserve local edits. Isolate parallel changes in worktrees. Never stage unrelated files. Destructive Git operations require explicit authorization.
Commit, push, publish or open PRs only as authorized by the current request. Verify author and committer before committing.

### Before handing off

- [ ] Requested behavior works within authority, privacy and distribution boundaries.
- [ ] Relevant builds, static checks, regressions and applicable smoke tests ran. Docs and records are current.
- [ ] Review the final diff and run `git diff --check`. Summarize changes, results, risks and unverified work.
