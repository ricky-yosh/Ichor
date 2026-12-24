# Working on Ichor

Read the [README](README.md) and run `git status --short --branch`. Preserve local edits.

## Trace the task

1. Find the workflow in the [live queue](PROGRESS/queue.md). Look up the exact contract ID
   in the [matrix](PROGRESS/matrix.md), for example [GUI-UX-009](PROGRESS/matrix.md#gui-ux-009).
2. Read the linked owner's assertion and [approved decisions](docs/decisions-made/README.md).
   Keep [proposals](docs/architecture/decision-queue.md) and uncontracted candidates separate.
3. For UI work, use the design IDs to open the [matching PNGs and MP4s](docs/design/README.md),
   including shared interactions. Use the [reverse index](PROGRESS/matrix.md#design-references) to start from a design.
4. Use [implementation.md](PROGRESS/implementation.md) for code, named tests and gaps.
   See [work.md](PROGRESS/work.md) for actual runs. A `recorded` test can be partial. A `pending`
   reference points to related work. Neither proves a pass.
5. Test the owner's acceptance criteria. Record [evidence](PROGRESS/evidence.md) by ID, build, fixture
   and profile. For [UI acceptance](PROGRESS/evidence.md#ui-acceptance), compare screenshots of the
   running app with the referenced states and test transitions and failure paths. Report backend,
   CLI and GUI results separately. Designs alone establish no feature commitment or runtime result.

## Boundaries to preserve

- One service holds the project lock and owns [bsqlite](storage/README.md). CLI and Rune use
  [typed JSON-RPC](docs/decisions-made/engine-control.md) even for reads. Enforce current capabilities
  and delegated scope server-side on every request.
- Reject invalid and stale edits without mutation. Publish state, revision, event and receipt atomically.
  Reconcile uncertain commits before retrying. Preserve personal workspace state. Isolate live worlds,
  runs and trials from authored state. Only explicit acceptance commits a trial edit.
- Keep grants, endpoints, raw diagnostics and private player data out of prompts, shared logs and Git.
  Use `--trust-code` only for trusted projects. Verify an independent release hash and confirm native
  launch separately. Exclude Debug handlers, test dependencies, verification adapters, faults and
  traces from shipped binaries and games.

For code changes, read the [development guide](docs/development.md) for Blood setup, subsystem rules,
builds and tests. Run focused regressions and affected process and smoke checks.

## Model-based testing

Use `blood test` and version-matched, test-only `pkg/verify` in development and CI.
No Tear setup. Read the [comparison](docs/research/blood-verification.md) before changing runners.
Rerun affected models and integrations, starting with [edit atomicity and stale revisions](verification/README.md).
Use `BLOOD_NO_VERDICT_CACHE=1` for replay and qualification. Keep [failure evidence](PROGRESS/evidence.md#reproduce-a-failure)
private, including original and minimized actions, seed, replay token or witness, first divergence,
command and versions. Distinguish sampling from proof.

## Records and generated files

Update guides and owner assertions when behavior changes. Maintain both ledgers by exact ID.
For docs alone, run the [Python progress checks](PROGRESS/README.md#reproduce-the-inventory-and-matrix).
Regenerate the matrix before the queue. Follow the [dependency and SDK rules](docs/development.md#generated-code-and-dependencies).
Never hand-edit generated files or restore Projections.

## Delivery and review

Fix root causes independently. Flag consequential decisions and blockers while continuing safe work.
Isolate parallel work in worktrees. Prefer Luna for exploration and Astra for implementation.
For significant architecture changes or high-risk work, spawn an independent Luna reviewer with
the diff, contracts and tests. If Luna is unavailable, self-review and disclose the gap.

Never stage unrelated files. Verify author and committer before committing. Commit, push, publish
or open PRs only as authorized by the current request. Destructive Git operations require explicit
authorization. Review the diff and run `git diff --check`. Summarize changes, checks, risks and
[unverified work](PROGRESS/evidence.md#what-a-status-means). Report failures, skips, refusals,
replay drift and missing coverage. For blockers, name the prerequisite, owner and next action.
