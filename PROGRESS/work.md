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
  and installer. `d822223` bound publication to the trusted source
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
- `0fdba30` connects the ordinary service and the development extension.
  It adds scene staging, linked music checks and destination identity to
  publication. `b859950` builds the editor, on-device dictation helper and
  installed player. Both server/CLI pairs, installer, editor and player
  built on macOS arm64. The five regular binaries passed the development
  marker scan. `python3 tests/speech/package.py` inspected the deployment
  targets and usage descriptions. No microphone or consent prompt was used.
- On those integrated tools, `python3 tests/launcher/check.py -v` verified
  creation and reopening with spaces in the path, local endpoint identity
  and explicit code trust (E2E-CODE-001, E2E-UI-001). The original
  `tests/launcher/workflow.py` ran the starter to the exit in eight ticks
  and verified the release manifest and executable. `python3 tests/input/check.py`
  exercised private inventory and terminal controls (SVC-INPUT-001,
  SVC-UI-001). `python3 tests/animation/check.py` compared poses, picks
  and real rendered pixels before and after a tick and refused access after
  revocation (SVC-ANIM-001, RENDER-CAPTURE-001).
- `python3 tests/gamecode/check.py GameCode.test_export_requires_original_destination_directory GameCode.test_export_requires_original_source_directory`
  rejected both swapped roots. `python3 tests/audio/check.py Audio.test_stems_rights_cancellation_and_package_link`
  verified the cue payload and notices, invalidated a pending release
  after an edit and marked the last release stale (EXPORT-001–005,
  SOUND-005). The linked ending case `python3 tests/playback/check.py`
  passed on the earlier integrated game service.
- `ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 tests/source_debug/check.py -v`
  launched a trusted development target, bound a source line, inspected
  its stack, stepped and continued to exit. The production and disposable
  databases must be separate. The first test used the same database and
  failed at production startup. After separating them, the scenario passed,
  including production rejection (E2E-CODE-004, SES-DEBUG-015). Blood
  0.0.19 did not emit local-variable records for this starter.
- `python3 tests/player/smoke.py` ran the native offscreen player harness
  against a real installed release with its source directory moved aside.
  Movement affected the cooked image, saving required an explicit action,
  reopening recovered the frame and a stale writer could not replace it
  (E2E-PROD-001). The inner test reported one pass with no skips. The
  enclosing log wrapper then failed assigning a read-only zsh variable.
  The editor monitor case in `2efe3be` recovered an edit, a world step,
  an artifact and a cancelled job over the integrated development service
  after a disconnect (GUI-EVENT-003/007/014).

## Current integration

The registered work queue remains [the 241 checks](matrix.md). The
[implementation index](implementation.md) links the source
and test declarations. An entry can have feature code
and still need hands-on QA or release evidence.

- `6f0f791` and `447af36` provide scoped scene browsing and recovery.
  `0753348` adds selectable 2D and 3D XPBD alongside the reference
  adapter. Unsupported shape and joint requests are rejected. Native
  portability checks cover a bounded fixture (EXE-BACKEND-002, PHYS-CAP-001).
- `5931f13` and `25f7ed9` implement frozen report review and verified
  copy (SUPPORT-002). The focused editor test covered stale replies,
  cancellation and changed bytes. Physical clipboard behavior is pending.
  `f610b71` exposes animation source import from Assets.
- `c7e61c9` rechecks published rights for cue-only and mixed scenes.
  `d4e3473` binds private trial retries, reads and acceptance to the
  caller profile and supplies paired rendered views (SES-PREVIEW-024).
  Legacy receipts without that profile still load but cannot be replayed.
  Trial collisions use static unit boxes at parent-adjusted positions.
  Mesh surfaces and animation offsets affect the image only.
- `c3f6538` adds scene selection and explicit rescan. `dd9ae92` and
  `81e910d` keep the reviewed source and parent directory open for
  the session. `python3 tests/content/check.py Content.test_workspace_rescan`
  accepted the original and refused replacements of either (CONTENT-014).
- `9706d8d` through `287f126` connect the Scene@2 interface, physics,
  actors, camera and game rules. `66318d3` and `6179b40` expose them
  through the service and launcher. `python3 tests/playback/templates.py`
  passed both games. The dungeon reached floor two on `dddddddde.` and
  the arena reached victory on `f.wwwddtf.`. The original Frame@1 game
  remains available. `e489743` adds private Scene@2 debugger input.
- At `6958d04`, `python3 editor/smoke.py build/ichord build/ichor --project --template roguelike --screenshot build/project.png`
  created, compiled, ran and packaged a project through the offscreen
  Rune editor. `python3 tests/player/smoke.py shooter` ran the installed
  3D game with its source moved, recovered query state and ammunition
  and blocked a stale save. Both export process tests passed. Five native
  editor tests covered music, scene selection and paired trials.
- `f21e345` and `6124aa3` expose verified replay through `play --record`,
  `recordings` and `replay`. The recording belongs to its writer and
  profile. Verification checks the engine, game build and current rights.
  A recording can hold 1,024 ticks. The archive allows 64 recordings,
  16 MiB and 256 deletion receipts. Play can continue beyond the recording
  limit. `addc768` allows confirmed removal after products expire.
  `54e1f8a` keeps job ownership across restart. Legacy private drafts
  with no profile remain inaccessible.
- `d4be264` and `a92927c` connect typed Actor fields and the inspector.
  `fcdda40` binds game events to clips in foreground and installed play.
  `ce54c7c` and `07d7644` add window and terminal remapping and preserve
  compatible saves across recooks. A changed schema needs a separate
  save root. `b903b5f` adds blank 2D and 3D games. `e0dbe3d` separates
  granting distribution rights from explicit publication.
- Integrated process checks after `579f584` covered
  `tests/point/authored.py`, `tests/playback/recordings.py`,
  `tests/launcher/workflow.py`, `tests/launcher/import_assets.py`,
  `LocalDelivery.test_installed_scene_and_saved_query`,
  `Jobs.test_job_stream_resumes_without_duplicate_terminals` and
  `LocalIPC.test_delegation_does_not_grant_project_access` (eight passes).
  The [Actor example](../docs/examples/actors.md) built with a minimal
  system PATH, packaged and ran twice without source. The saved health
  went from eight to seven to six.
- At `85adc6b` with `6c50b63`, three process tests exercised private music
  forks, doorway recovery and rejection of a corrected asset binding.
  Eight native tests exercised launcher, navigation, music, recording
  and player setup. A relocated Ichor.app built and played a blank 3D
  project under the system PATH. The tools found the installed Blood
  compiler. Neither app requires development binaries.
- `d8ff001` adds continuous installed play with pause on focus loss or
  a gap over five seconds. `6185caf` includes Finder installation to a
  new directory on the startup disk. `e116b79` mixes simultaneous events
  and retains overlapping audio. `6a6dff5` bounds native processes.
  `3c1da55` includes release identity in local reports. `6b9a95b` adds
  CLI recovery hints. `ed03638` pins generator inputs to exact asset
  revisions. Reimport ambiguous legacy inputs before publication.
- `9e757ac` integrates opt-in fixed-step motion with published animation,
  contacts, replay and installed play. Four native tests passed in
  `engine/gamecode/{root_motion,dynamics,runtime_motion}_tests.blood`.
  `python3 tests/launcher/workflow.py Workflow.test_motion_replay_and_installed_contacts`
  built [the puck](../docs/examples/puck.blood), replayed four ticks,
  installed it and observed contact begin, continue and end across three
  launches with the source moved aside. The same build passed
  `Content.test_project_input_custody`,
  `LocalReports.test_review_save_restart_and_revocation` and both IPC
  checks for raw Debug access and delegated project access. A 2D project
  from before the motion extension played on its old build and after
  recompilation with identical movement and unchanged game source.
- At `0bfe8f3`, `python3 tests/preview/game.py -v` exercised an edited
  scene through an unmodified 2D template. The authorized owner compared
  the same action, picked the proposed object and observed the other
  writer's denial. Changing a source byte blocked stepping, rendering
  and accepting. Restoring the source allowed one accepted edit. A
  restarted service recovered the same receipt. The separate doorway
  process check passed. `cdc9bca` adds both choices to the inspector.
  The two editor module tests use fixture build metadata and real
  template source. Only the four known template systems can run in this
  private comparison. Unrecognized native code returns `preview.unsafe`.
- At `d70a7b8`, `python3 tests/audio/check.py Audio.test_authored_victory_trial Audio.test_private_draft_forks_one_level_with_reversible_selection`
  and `python3 tests/point/authored.py` passed. These compared the exact
  live and saved victory, rejected a damage event on the same tick and
  checked a reversible private fork. The authored music path requires
  60 Hz. This checks the rendered sound data and event selection.
- `6aa0bce` selects the development host for content, packages and
  installation. The worker's five native checks and Mac update/rollback
  case passed, including rejection of a foreign target. Linux x86-64
  remains untested here. `4c2ac5e` reports the physics selector's
  diagnostic without echoing arbitrary adapter text. Five focused
  native checks passed on the worker.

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
budget or release approval has been granted. LLDB launch and stepping
are distinct from process attachment, which macOS denied.
Hosted CI awaits an authorized push. Local checks do not establish remote
profile support. Physical displays and projectors, device audio, power loss,
hardware-specific behavior and extensive benchmarks remain manual QA.
Keep visual design decisions with the project owner.
