# Local integration ledger

The integration branch is `dev`, based on public `ricky-yosh/Ichor` main
`14c5001e6906ddb6a730acb915635737e9535afc`. Nothing has been pushed.
The [queue](queue.md) joins the registry to the gate graph and journey
handoffs. The [matrix](matrix.md) links all 241 acceptance IDs to their
[implementation references](implementation.md). Keep the 62 scope and six
profile candidates separate. A partial test below does not close an ID.

## Beta scope

Start with [a local project](../docs/getting-started.md) and the
[Rune editor](../editor/README.md). Develop against the full feature set.
Run focused regressions for core behavior, data integrity, permissions and
player privacy. Exercise integrated user journeys periodically. Use independent
Luna review for consequential architecture and high-risk changes. Keep
exploratory QA and formal qualification separate from feature status.
The [CI workflow](../tools/ci/README.md) keeps the longer checks opt-in.

## Integration and verification

- `286e785` pinned Blood 0.0.19. Local fast-forward from
  `codex/toolchain` retained the worker commit unchanged. The installed
  macOS arm64 archive receipt matched [setup](../docs/research/blood-setup.md).
  Tagged source `2d107f137191b2c89b36998034017627a48fbf34` differs from
  the installed skill only in the manual install version. With that checkout
  outside Ichor, `bash skills/blood/check-examples` passed 49 tests in
  16 examples. These are upstream tool checks.
- `04333bf` added the command envelope for SES-TYPE-002. After independent
  review, duplicate detection sorts decoded keys. From that checkout,
  `blood test --engine native` and `blood test --engine vm` each passed
  two tests, with no skips or refusals. `blood check` and `blood lint`
  passed. This exercises parsing and response correlation only.
- `5145dee` integrated the ordinary client, service, development-only tools
  and installer. `d822223` bound publication to the configured export
  directory identity. A real directory replacement reproduced the original
  issue. The integrated fix passed the gamecode process checks, update and
  rollback, three report checks and six IPC checks on macOS arm64.
- `c8433fa` connects content publication, jobs, scoped audio links,
  project-backed worlds, isolated runs, physics and development diagnostics.
  `3730187` adds the launcher. On this integration, `sh tools/build.sh dev`
  produced the two server and CLI pairs. Run `python3 tests/launcher/check.py`,
  `python3 tests/live/check.py` and `python3 tests/diagnostics/check.py`
  to exercise project creation, conflict-free reopening, project and run
  isolation, step recovery and protected diagnostics. Two live workflows,
  one launcher workflow and one diagnostics workflow passed. The launcher
  compared verification pins to a one-tick recording and inspected the joint
  fixture. A copied locator could not shut down the other project.
- `285a0e1` integrates scene transforms, typed PNG and OBJ sources, local
  co-op and native editor controls. `b033e0a` adds scene-based rendering,
  presentation cameras, installed game play, batch game code and the
  corresponding discovery contracts. `413107b` adds isolated authored
  runs and the CLI workflow code. These are integration points. Backend
  routes and tests for the combined paths are tracked separately.

## Scene edit pilot

The development harness at `45eda20` uses the pinned Blood compiler and
test-only `pkg/verify`. The integrated macOS run used the real bsqlite
store, both normal clients and the separate development controls. The
finite domain reached 1,781 states and 23,148 edges at depth six. Its
exhaustion applies to that model alone. The sampled run accepted 256
histories at seed 41. The real process run checked 13 fixed and 61 generated
actions. Missing stream segments and missing fault witnesses reported
incomplete evidence. A planted partial commit produced a five-action failure.
Reduction retained two actions in 87 attempts. Both histories passed on
the clean binary. Seven native tests and both replay processes passed.

The integrated `sh verification/qualify.sh` invocation exited 2 after both
replays. Its final shell command was read during an edit to the running
script. Keep this invocation incomplete. The updated copy step in `2d2a057`
passed `sh -n` and reproduced the lock from an isolated copy including
the nested platform package. The long suite remains available on demand.
The pilot excludes uncontrolled scheduling, restricted projections and
power-loss recovery.

## Active branches and dependencies

Each name below is a local `codex/` branch. Workers use separate worktrees.
Check personal author and committer identities and preserve worker commit
ancestry on dev. Use `git branch --no-merged dev` for outstanding tips.

| Work | Branches | Integration dependencies |
| --- | --- | --- |
| Inventory and qualification | ledger, probes, platform | Registry, gate definitions, tagged compiler |
| Runtime and world | ecs, schedule, live, physics | Identity, clock and safe-point checks |
| Session and tools | scene, ipc, cli, catalog, support, jobs | RPC, local grants, durable publication |
| Scene pilot | model | Two CLI clients, one authority, retained stream and witnessed development failure |
| Build, assets, distribution | gamecode, content, export | Pinned compiler, product generation, jobs |
| Game execution | input, animation, audio, render, playback, net | Fixed ticks, scene and versioned content |
| Creator workflows | point, preview, ui, presets | Authoritative edits, isolated playback, authorized views |

## Open qualification

macOS arm64 is a development host. No shipping profile, performance
budget or release approval has been granted. LLDB breakpoint binding
does not establish live debugging. macOS denied process attachment.
Hosted CI awaits an authorized push. Local checks do not establish remote
profile support. Physical displays and projectors, device audio, power loss,
hardware-specific behavior and extensive benchmarks remain manual QA.
Keep visual design decisions with the project owner.
