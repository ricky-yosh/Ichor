# Run, diagnose and deliver

[Source audit](README.md) · [Code and controls](creators.md) · [Private trials](collaboration.md#try-before-accepting) · [Player guide](../../../player/README.md)

## Which game is advancing?

[49](../../../PROGRESS/matrix.md#design-49) · [50](../../../PROGRESS/matrix.md#design-50) · [51](../../../PROGRESS/matrix.md#design-51)

- **Play** · [`Editor.play`](../../../editor/game.blood) starts a seeded
  roguelike or shooter with `game.run`. `game.resume` advances a checkpoint
  by six ticks per input. [`game`](../../../backend/domains.blood) checks
  project, revision and content generation. Stop clears the local game,
  input queue and optional audio capture.
- **Build and play** · Choose an object with a Transform and review
  [`run.start_authored`](../../../editor/authored.blood). The
  [service](../../../engine/live/authored.blood) requires build access,
  trusted source and the active build. `run.play` advances the owner's
  copy against an observation. Pause clears unsent timed presses. A
  submitted batch can finish. Refresh with `run.snapshot`. Checkpoint
  and rewind use private progress. `run.close` releases the run.
  Compare [`live test_scene_game_checkpoint_and_spawned_picks`](../../../integration/authored_live_tests.blood)
  with the [clock test](../../../editor/authored_clock_tests.blood).
  After rewind or focus loss reject delayed [turn sound](../../../editor/run_sound.blood)
  and stale frames. Capture the original scene selection on exit.
- **Isolated simulation** · The regular CLI can also queue and step a
  [`run.start` fixture](../../../engine/live/runs.blood) without project
  code. Compare [`live test_project_and_isolated_run`](../../../integration/live_tests.blood)
  with a live observer. Neither private mode grants live clock control.
- **Live world** · [`live_world`](../../../editor/monitor.blood) shows a
  safe point, positions, pinned inputs and retained events. A
  [world-targeted `edit.apply`](../../../engine/live/dispatch.blood)
  requires world edit access. The separate [Debug CLI](../../../dev/cli/main.blood)
  and [development service](../../../dev/live/control.blood) support
  `debug.pause`, `debug.queue`, `debug.step` and `debug.resume`.
  The monitor alone supplies no Step button. It reports a mismatch of
  pinned project revision or content generation. It does not demonstrate
  [editing beside Play](../../architecture/tooling/inspector-continuity.md#edit-beside-play)
  in UX-075 or adoption of new physics.

For [SES-DEBUG-015](../../../PROGRESS/matrix.md#ses-debug-015), run the
[paused door check](../../architecture/tooling/agent-debug.md#paused-door-check)
with a second observer. Verify movement without clock advance, a failed
step with input intact and one successful tick still paused after retry.
Check [ordinary and production denial](../../../integration/ipc_tests.blood)
and an unchanged project separately.

## Reproduce a run

[54](../../../PROGRESS/matrix.md#design-54) · [55](../../../PROGRESS/matrix.md#design-55)

**Inspect current recording** uses [`Editor.history_action`](../../../editor/run_recordings.blood).
Save before closing or continuing past tick 1,024. Compare `run.replay`
with [`run.replay_recording`](../../../engine/live/archive.blood) after
reopen and `ichor replay` ([`replay_saved`](../../../cmd/launcher/recordings.blood)).
Check writer, profile, build, content rights and the
[first divergent tick](../../../engine/live/replay.blood). Select
[verified events](collaboration.md#point-and-correct) by occurrence.
Review deletion by ID even when names coincide. Extend
[`recordings test_private_recording`](../../../integration/recordings_tests.blood)
through expired access and interrupted replay.

`ichor visual compare` ([`execute`](../../../cmd/visual/command.blood)) checks saved
frames offline. [`workflow test_visual_capture_and_review`](../../../integration/workflow_authoring_tests.blood)
covers baseline review. The [source-debug fixture](../../../tests/source_debug/README.md) needs
trusted development code and LLDB permissions. It supplies no in-editor
debugger. A timeline, issue flag and integrated failure browser remain open. [Historical recording checks](../../../PROGRESS/work.md#reopened-recording-and-personal-workspace)
used Rune offscreen.

## Diagnose a failure

[52](../../../PROGRESS/matrix.md#design-52) · [53](../../../PROGRESS/matrix.md#design-53) · [58](../../../PROGRESS/matrix.md#design-58)

**Job monitor** watches one authorized job. [`Editor.job_action`](../../../editor/monitor.blood)
checks identity and synchronization before review of execution,
cancellation or retrieval. Compare [`job.get`](../../../engine/jobs/dispatch.blood) and
[`job.changes`](../../../backend/session.blood)
after hiding and reconnecting. Require [`JobArtifact.verified`](../../../editor/streams.blood)
to match ID, type, bytes and digest. Repeat
[`jobs test_job_stream_resumes_without_duplicate_terminals`](../../../integration/jobs_tests.blood)
with a stale capture and a cancellation race.
[`Session.resume_jobs`](../../../editor/recovery.blood) resumes the watched
job after reconnect. A selected monitor does not establish
[multi-job review without interruption](../../architecture/tooling/canvas-contract-map.md#job-results-without-interruption).

**Layout diagnostics** offers a separate [owner support report](../../../editor/support.blood).
`diagnostics.report` freezes a preview. Copy rechecks
[`diagnostics.get`](../../../engine/support/report.blood). Check expiry,
revocation and changed bytes against [SUPPORT-002](../../../editor/support_tests.blood).
Keep [private capture](../../../dev/diagnostics/dispatch.blood) and
`debug.source.run` ([`handle`](../../../dev/source_debug/control.blood)) in development.
[LLDB launch checks](../../../PROGRESS/work.md#continuous-builds) leave
attachment separate. The [Linux migration](../../../PROGRESS/work.md#blood-0023-migration)
lacked LLDB. [CPU spans](../../../PROGRESS/matrix.md#perf-03) cannot
establish GPU completion. Console links and a profiler remain studies.

## Build, publish and install

[56](../../../PROGRESS/matrix.md#design-56) · [57](../../../PROGRESS/matrix.md#design-57) · [59](../../../PROGRESS/matrix.md#design-59)

1. [`build_controls`](../../../editor/builds.blood) offers development
   and release builds. Review `source.reconcile` for changed disk inputs,
   `code.build` for a candidate and `code.restart` for activation.
   `ichor build` ([`compile_and_activate`](../../../cmd/launcher/workflow.blood)) combines these
   operations. On lost reply query [the exact build or restart receipt](../../../cmd/launcher/build_tests.blood)
   and compare current status. Verify that a [compile failure](../../../integration/gamecode_tests.blood)
   leaves the prior build available.
2. **Package project** reviews [`project.stage`](../../../editor/package_project.blood)
   with scene license and attribution, then content preparation and
   publication. Activate a matching release. Compare
   `ichor package` ([`publish`](../../../cmd/launcher/publish.blood)) with
   [`export.prepare` and `export.publish`](../../../engine/delivery/export.blood).
   The [service](../../../backend/session.blood) checks build authority,
   trusted source and output directory identity.
   [Targets follow the build host](../../../engine/delivery/README.md).
   Remove a dependency, revoke rights or change the source. Verify
   [refusal before publication](../../../PROGRESS/matrix.md#export-005),
   keep the prior release and review fresh inputs before retry.
3. **Copy release SHA-256** and **Show export in Finder** recheck
   [`export.get`](../../../editor/package_project_copy.blood) and current
   scope. Finder needs a launcher project on macOS. Verify an independent
   builder hash. [`Setup.install`](../../../player/setup.blood) calls
   [`install_new`](../../../engine/delivery/finder.blood) for an unused
   destination. Native launch requires another review.
   [`LocalPlay.save`](../../../engine/delivery/play.blood) keeps progress
   in the installation. Compare [`player installed shooter`](../../../integration/player_tests.blood)
   with [CLI update and rollback](../../../integration/export_release_tests.blood).
   [Earlier host checks](../../../PROGRESS/work.md#coverage-at-the-beta-handoff)
   leave native picker, Finder and clipboard behavior to verify.

The [player smoke driver](../../../tests/player/smoke.py) requires a separate fixture.
The [player main loop](../../../player/main.blood) opens a reviewed
installation. [Setup tests](../../../player/setup_tests.blood) use headless
fields. [Control tests](../../../player/controls_tests.blood) check held keys
and focus loss. [Host tests](../../../player/host_tests.blood) return early
without a smoke fixture. Keep editor controls out of shipped games. The
[desktop bundle script](../../../tools/desktop/macos.sh) copies selected
executables and resources. Inspect archives for docs and design media as
well as the [production binary exclusions](../../../tools/ci/native/scan.blood).
