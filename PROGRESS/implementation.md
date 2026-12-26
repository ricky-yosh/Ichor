# Implementation references by contract

Find the exact ID in the [matrix](matrix.md) and open the corresponding
group below. The [reading guide](#reading-the-references) explains the
test pointers and gaps. For scoped results see the [work log](work.md)
and [evidence rules](evidence.md). The [beta review](work.md#beta-audit)
and [handoff](work.md#coverage-at-the-beta-handoff) apply to earlier revisions.

For editor work, follow the [source walk](../docs/design/audit/README.md).
A ledger row can link an older model or partial control. Its remaining-work
cell and the current owner define the gap. No reference grants visual credit.

### Beta workflows

- **Start a project.** On macOS the [desktop build](../tools/desktop/macos.sh)
  produces **Ichor** and **Ichor Player**. In the [editor](../editor/README.md)
  choose **Open project** or **Create from template**. Start with **Starter**,
  [Empty 2D or Empty 3D](../docs/examples/new-game.md), or an editable game.
  [Lantern Vault and Signal Ridge](../docs/examples/editable-games.md) include
  a three-floor dungeon and a 3D arena. [Build both with sound](../docs/examples/editable-games.md#try-both-games-with-sound)
  to try the editable scores and separately installed games.
- **Edit a scene.** Set [Actor properties](../docs/examples/actors.md) or
  add a [versioned component](../docs/examples/components.md) such as `Loot@1`.
  Inspect its fields in a live world and read them from a Blood system.
  Use Assets or [`ichor import`](../docs/examples/import.md) to add files.
  For generated art, [record exact project inputs](../docs/examples/import.md#pin-a-generator-input)
  so exported work carries its required credits.
- **Move actors.** Use [game events](../docs/examples/animation.md) to play
  or blend clips. [Fixed-step motion](../docs/examples/motion.md) lets a
  system request a position, root displacement or simulation. Probes see
  the solved pose. The next tick can react to contacts.
- **Play and record.** **Build and play** runs trusted project code privately.
  Step manually or choose **Run continuously** if the game defines an idle
  action. The editor pauses at tick 1,024 so you can [save a recording](../docs/examples/recordings.md)
  before continuing. Reopen it with the original writer and profile to
  verify a selected tick. **Play** runs a seeded example.
- **Compare pictures.** [Capture a sequence](../docs/examples/visual.md)
  using `ichor play --capture`. Review exact pixels, tolerances and
  object masks with `ichor visual`. A game recording separately checks
  actions, state and ordered events.
- **Create together.** [Point & Tell, playable previews and Music](creator-workflows.md)
  let you correct an event target, play both versions of an edit in a
  supported template or audition a private cue at a verified victory.
  **Agent Activity** lets you review Undo and Redo against the original edit.
  The [agent brief](../editor/brief.blood) and [support report](../editor/support.blood)
  have separate copy actions.
- **Install a release.** In **Package project** refresh the export, then
  choose **Copy release SHA-256**. On macOS [install with Finder](../player/README.md#install-with-finder)
  into a new folder. Check the hash independently and run only code from
  a trusted builder. Launch requires a separate review. The [desktop player](../player/README.md#controls-and-sound)
  can play music and overlapping effects. The terminal player shares
  saved progress and runs silently. Use the CLI for [updates and rollback](../engine/delivery/README.md#install-and-update).
- **Inspect a session.** Separate grants control [local shared play](../tests/net/README.md),
  [input sessions](../engine/input/README.md) and [source debugging](../tests/source_debug/README.md).
  The debugger requires a trusted development build and LLDB launch permission.
  [CLI recovery hints](../engine/cli/response_recovery.blood) explain how to
  inspect a failed request or recover its original outcome.

### Remaining product work

- **Current limits.** [Paired game trials](../engine/preview/README.md#game-mode)
  run built-in systems for the four unmodified scene templates. Use
  **Build and play** for custom code. [Private scene ending trials](../engine/audio/README.md#try-a-victory-from-build-and-play)
  require a verified victory at 60 Hz and the original published binding.
- **[Asset authoring](../docs/decisions-made/asset-authoring.md).** Terrain,
  mesh editing with S05, sprites, painting and sequencing are planned.
  The [shared checks](#cap-authoring) and five workflow groups below
  point to related code only.
- **Host support.** [Local packages](../engine/delivery/README.md) target
  the build host. macOS arm64 and Linux x86-64 have separate package
  formats. Linux targets headless and terminal use. Its runtime still
  needs host verification. Finder installation and desktop sound use macOS.
- **Conditional profiles.** Code changes can restart a build. Preserving
  state during hot reload and editing over a remote transport depend on
  separate profiles. Local grants apply to the local service.
- **Decisions and verification.** [Target selection and release approvals](decisions.md#pending-decisions)
  remain open. The [scope and profile candidates](scope-review.md) are separate
  from the contract IDs. [Agent workflow comparisons](#cap-agent-ux) need
  agreed baselines. Physical displays, microphones, device audio, power loss
  and extended benchmarks remain [manual QA](../tools/platform/README.md#manual-beta-checks).

### Reading the references

A **recorded** mapping names a test of at least part of the assertion.
A **pending** mapping points to related work. These labels track references
and leave the run outcome open. The last column distinguishes implementation
limits from checks, **Manual QA**, **Conditional** profiles and **Research**.

For checks spanning several surfaces, parentheses name only what the
primary test declaration exercises. A GUI test can exercise a reducer with
in-memory data. A backend assertion can use an in-process handler. Neither
demonstrates a CLI invocation, a visible window or device behavior. Follow
the other links in the row for supplemental cases. Surface labels on
those links identify a related test file without claiming the named test
exercises that path. Use the [matrix](matrix.md)
to see unmapped surfaces and [work log](work.md) to find scoped observations.

`python3 PROGRESS/tools/implementation.py` checks paths and declarations.
The [process drivers](../integration/README.md) check real tools. Run the
[host-specific pairs](native-parity.md#pairs-still-required) separately.
A declaration alone cannot qualify a target.

## CAP-ECS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| ECS-CHANGE-001, ECS-MUT-002 | recorded | [engine/ecs/transform.blood](../engine/ecs/transform.blood) | [ECS-MUT-002 ECS-CHANGE-001 reject stale writes and report semantic changes](../engine/ecs/world_tests.blood) | Repeat against session revisions from two writers and compare field identities after reload. |
| ECS-COMP-001 | recorded | [engine/ecs/authored.blood](../engine/ecs/authored.blood) | [ECS-COMP-001 versioned component commands preserve the four ECS wire constraints](../engine/catalog/components_tests.blood) | The [inspector](../editor/component_data_tests.blood) can add a versioned schema and edit integer, flag, text and vector fields. [Treasure](../docs/examples/components.md) reads the same data from a Blood system. Use a new version for incompatible field changes. |
| ECS-COMP-002, ECS-EVENT-001 | recorded | [engine/ecs/edit.blood](../engine/ecs/edit.blood) | [ECS-COMP-002 ECS-EVENT-001 one structural barrier publishes stable command order and immutable reads](../engine/ecs/edit_tests.blood) | Observe a reader across a mixed spawn and removal barrier. Replay under varied worker completion order. |
| ECS-ID-001, ECS-ID-003 | recorded | [engine/ecs/query.blood](../engine/ecs/query.blood) | [ECS-ID-001 ECS-ID-003 rename, reparent, duplicate and file move retain durable references](../engine/ecs/relations_tests.blood) | Repeat the persisted hierarchy round trip through the project service and inspect remapped references. |
| ECS-ID-002 | recorded | [engine/ecs/world.blood](../engine/ecs/world.blood) | [ECS-ID-002 exact placement and nested override lookup remap forward references](../engine/ecs/relations_tests.blood) | Discover both placements through an authorized client and reject stale overrides. |
| ECS-ID-004 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Reimport changed bytes after the move and resolve the original scene reference. |
| ECS-MUT-001 | recorded | [engine/ecs/edit.blood](../engine/ecs/edit.blood) | [ECS-MUT-001 late invalid values and foreign links roll back all effects including event allocation](../engine/ecs/edit_tests.blood) | Check the same typed rejections and event cursor through the process boundary. |
| ECS-OBS-001 | recorded | [engine/ecs/edit.blood](../engine/ecs/edit.blood) | [ECS-OBS-001 every safe-point field is checked after simulation advances without a revision](../engine/ecs/edit_tests.blood) | Race a real world step against an edit and compare the accepted and rejected observations. |
| ECS-OWN-001, ECS-REL-001 | recorded | [engine/ecs/relations.blood](../engine/ecs/relations.blood) | [ECS-OWN-001 ECS-REL-001 reject references to descendants, detach and cascade in key order](../engine/ecs/relations_tests.blood) | Retain the deletion order, cycle policy and cross-world refusals for the selected descriptor set. |
| ECS-QUERY-001 | recorded | [engine/ecs/query.blood](../engine/ecs/query.blood) | [ECS-QUERY-001 component, relationship and singleton projections survive storage reordering](../engine/ecs/world_tests.blood) | [Treasure](../integration/workflow_authoring_tests.blood) reads the registered Loot@1 schema and queries entities that have it. Compare required, optional and excluded fields across the selected storage backends. |
| ECS-SCHED-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-DET-001 exact integer reductions report first divergent tick](../engine/schedule/executor_tests.blood) | Extend the integer comparison to a game command log with conflicting writes. Verify rejection or ordering and compare contract-visible results between serial and parallel runs. |
| ECS-SCHED-002 | recorded | [engine/schedule/plan.blood](../engine/schedule/plan.blood) | [EXE-SCHED-002 and EXE-SCHED-004 shared reads, write conflicts and opaque isolation](../engine/schedule/plan_tests.blood) | Exercise exclusive access with native work in flight. Verify that a declaration alone cannot permit overlapping world mutation. |
| ECS-SNAP-001 | recorded | [engine/ecs/query.blood](../engine/ecs/query.blood) | [ECS-SNAP-001 semantic snapshots remap live handles](../engine/ecs/world_tests.blood) | Record a diagnostic round trip after a process restart with independent handle allocation. |
| ECS-WORLD-001 | recorded | [engine/ecs/world.blood](../engine/ecs/world.blood) | [ECS-WORLD-001 foreign, retired, reused and rebased handles never resolve](../engine/ecs/edit_tests.blood) | Check stale handles after a full service restart and world recreation. |

## CAP-EXEC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| EXE-BACKEND-001 | recorded | [engine/schedule/backend.blood](../engine/schedule/backend.blood) | [EXE-BACKEND-001 reject missing requirements and undeclared fallbacks](../engine/schedule/backend_tests.blood) | Check negotiation before world creation and retain the reported dimensions and optional fallback. |
| EXE-BACKEND-002 | recorded | [engine/physics/selection.blood](../engine/physics/selection.blood) | [EXE-BACKEND-002 portable world and the same game operations across selected adapters](../engine/physics/selection_tests.blood) | The reference and XPBD adapters share engine handles and a portable scene. Check dimensions, tolerances and event policy for the selected profile. |
| EXE-BACKEND-003 | recorded | [engine/schedule/backend.blood](../engine/schedule/backend.blood) | [EXE-BACKEND-003 extensions need a declared version and matching schemas](../engine/schedule/backend_tests.blood) | Exercise namespaced extension discovery and refusal through a real client. |
| EXE-BACKEND-004 | recorded | [engine/physics/selection.blood](../engine/physics/selection.blood) | [EXE-BACKEND-002 portable world and the same game operations across selected adapters](../engine/physics/selection_tests.blood) | A portable restore allocates fresh handles. Keep pinned checkpoints tied to the original adapter and build. |
| EXE-BARRIER-001 | recorded | [engine/schedule/barrier.blood](../engine/schedule/barrier.blood) | [EXE-BARRIER-001 structural writes apply once in admission order across lost replies](../engine/schedule/barrier_tests.blood) | Repeat queue, stale rejection and lost replies with two processes at a live barrier. |
| EXE-CONCUR-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-DET-001 exact integer reductions report first divergent tick](../engine/schedule/executor_tests.blood) | Also exercise [both pool orders and the negative witness](../engine/schedule/publication_tests.blood). Pin the backend and build. Repeat with a game command log and retain the state and event comparison for each tick. |
| EXE-DET-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-DET-001 exact integer reductions report first divergent tick](../engine/schedule/executor_tests.blood) | Declare the supported determinism boundary. Check input order and external commands through the same seeded run. |
| EXE-OBS-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-OBS-001 pause, one live Step, then bounded isolated ticks with per-system trace](../engine/schedule/executor_tests.blood) | Record capability status and timing provenance beside the ordered trace on the selected host. |
| EXE-PLUGIN-001, EXE-PLUGIN-004 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-001 and EXE-PLUGIN-004 verify independent provenance before loading](../engine/schedule/plugins_tests.blood) | The [trusted template host](../engine/gamecode/template_host.blood) validates the active build and registered systems before activation. **Conditional.** Loading an arbitrary native or guest binary requires a separate host profile. |
| EXE-PLUGIN-002 | recorded (backend, CLI) | [engine/gamecode/template_host.blood](../engine/gamecode/template_host.blood) | [game test_interactive_draft](../integration/draft_tests.blood) | A [paired game trial](../engine/preview/README.md#game-mode) executes two calls and reports the lifecycle through unload. The [scheduler cases](../engine/schedule/plugins_tests.blood) cover stale and quiescent callbacks. |
| EXE-PLUGIN-003 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-003 rollback removes only provisional registrations in reverse](../engine/schedule/plugins_tests.blood) | Retain cleanup evidence with pending callbacks, resources and a failing native initializer. |
| EXE-SCHED-001 | recorded | [engine/schedule/plan.blood](../engine/schedule/plan.blood) | [EXE-SCHED-001 graph order and set dependencies ignore registration order](../engine/schedule/plan_tests.blood) | Capture graph edge reasons for a project containing user systems and extension sets. |
| EXE-SCHED-002 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-SCHED-002 access checks and failed callbacks discard provisional state](../engine/schedule/executor_tests.blood) | Exercise undeclared access with overlapping native callbacks and verify publication remains atomic. |
| EXE-SCHED-003 | recorded | [engine/schedule/plan.blood](../engine/schedule/plan.blood) | [EXE-SCHED-003 reject ambiguous and cross-phase dependency graphs](../engine/schedule/plan_tests.blood) | Trace all four contexts across a live frame and check read visibility. |
| EXE-SCHED-004 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-SCHED-004 worker rendezvous precedes opaque caller-thread reduction](../engine/schedule/executor_tests.blood) | Check the lane and reason in exported diagnostics. Exercise a native callback with other world access in flight. |
| EXE-TIME-001 | recorded | [engine/schedule/clock.blood](../engine/schedule/clock.blood) | [EXE-TIME-001 paused maintenance and single live step](../engine/schedule/clock_tests.blood) | The editor and installed player start in manual mode. The [editor clock](../editor/authored_clock_tests.blood) waits for presentation and pauses when focus leaves. Compare wall, simulation and frame times for a retried Step. |
| EXE-TIME-002 | recorded | [engine/input/pacing.blood](../engine/input/pacing.blood) | [EXE-TIME-002 busy worker defers input and bounded catch-up drops excess time only](../engine/input/pacing_tests.blood) | The player and [editor](../editor/authored_clock_tests.blood) process up to four ticks per batch and report missed intervals. A busy worker retains queued input. The [scheduler tests](../engine/schedule/clock_tests.blood) cover both overload policies. |

## CAP-SESSION

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SES-ATOMIC-019 | recorded (backend, CLI) | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [scene CLI precommit rollback and unarmed control](../verification/pilot_tests.blood) | Compare injected rollback with the unarmed control. The [bsqlite adapter](../storage/src/database.blood) has [crash checks](../integration/storage_tests.blood) either side of publication. Check the service lock and recovered client views separately. **Manual QA** covers physical power loss. |
| SES-CATALOG-013 | recorded (backend) | [engine/catalog/registry.blood](../engine/catalog/registry.blood) | [SES-CATALOG-013 every definition has a unique target, valid examples and a closed schema](../engine/catalog/protocol_tests.blood) | [Discovery](../engine/catalog/discover_tests.blood) compares OpenRPC at equal depth and checks bounded references separately. Compare CLI help and client types. Reject an incompatible schema change in CI. |
| SES-CHECKPOINT-014 | recorded (backend, CLI) | [engine/live/game.blood](../engine/live/game.blood) | [live test_scene_game_checkpoint_and_spawned_picks](../integration/authored_live_tests.blood) | An authored run restores the saved state under a new observation epoch, even after a lost rewind reply. Keep stale handles invalid after further play. |
| SES-CONFLICT-005 | recorded (backend, GUI) | [engine/scene/read.blood](../engine/scene/read.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Repeat the two-client race with restricted changed paths and a lost reply. |
| SES-CONVERGE-012 | recorded (GUI) | [editor/recovery.blood](../editor/recovery.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional monitor scenario disconnects the editor while another writer edits, advances the world and cancels a job. Compare the restored authorized projection after an access change. |
| SES-CURSOR-021, SES-EVENT-004 | recorded (GUI) | [engine/scene/read.blood](../engine/scene/read.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Stall preview delivery during edit, Undo and Redo. Compare both clients and retained audit IDs. |
| SES-DEBUG-011 | recorded (backend) | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-011 ordinary control denial and named override](../dev/live/control_tests.blood) | Pair the traced override with the identical raw request on a packaged release. Confirm refusal without any immediate or later effect. |
| SES-DEBUG-015 | recorded (backend, CLI) | [dev/live/control.blood](../dev/live/control.blood) | [live test_paused_door_step_and_restart](../integration/live_tests.blood) | The CLI case covers a failed physics step, a lost reply and a restart. Replay the [clock model and planted Step fault](../dev/live/model_tests.blood). Keep the edit, observer and simulation clock aligned when adding live controls. |
| SES-DISC-001 | recorded (backend) | [engine/catalog/registry.blood](../engine/catalog/registry.blood) | [SES-DISC-001 game trials require trusted owner access and preserve ordinary geometry trials](../engine/catalog/dispatch_tests.blood) | Discovery gates paired template play on direct owner, edit, build and source access. [Motion discovery](../engine/catalog/verification_tests.blood) exposes solver state and play or replay errors. Compare shipping and development catalogs. |
| SES-OBS-017 | recorded (backend) | [engine/live/transactions.blood](../engine/live/transactions.blood) | [SES-OBS-017 stale observation after Step at the same revision](../dev/live/control_tests.blood) | Submit stale and fresh world edits through the ordinary CLI at the same revision. |
| SES-PREVIEW-020 | recorded (backend, CLI) | [engine/delivery/export.blood](../engine/delivery/export.blood) | [export test_release_update_and_rollback](../integration/export_release_tests.blood) | Current-only export refuses an intervening edit. Historical output keeps its pinned hash and stale label. Preserve the same distinction when content is republished. |
| SES-PREVIEW-023 | recorded (backend, CLI, GUI) | [editor/graphics.blood](../editor/graphics.blood) | [editor graphics preference survives restart and one-off Final](../integration/graphics_tests.blood) | The [editor worker](../editor/host_tests.blood) checks the reviewed save, restart, first frame, temporary Final and return to the saved plan. [CLI tests](../integration/presets_tests.blood) exercise namesakes and moves. Keep cancellation and refusal independent of project and export settings. |
| SES-READ-003 | recorded (backend) | [engine/scene/read.blood](../engine/scene/read.blood) | [scene browsing and recovery preserve scene identity across interleaved project transactions](../engine/scene/scenes_tests.blood) | Multiple scenes share a project revision. Check that the selected scene, observed changes and field revisions still agree after switching. |
| SES-REDACT-022 | recorded (backend) | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene scoped history conceals private occurrences, hidden siblings, and unavailable endpoints before paging](../engine/scene/inspect_tests.blood) | [Custom component projections](../engine/catalog/components_tests.blood) filter restricted event data and delegated operations. Compare authorized snapshots and hidden history again after a grant changes. |
| SES-REDO-010 | recorded (backend) | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene undo and redo preserve unrelated fields and append attributed events](../engine/scene/undo_tests.blood) | [GUI · Agent Activity](../editor/navigation_tests.blood) reviews the original transaction for Undo and Redo. Check history after a retry, a fresh edit or a change of permission. [CLI · reversal sequence](../integration/workflow_saves_tests.blood). |
| SES-RESUME-007 | recorded (GUI) | [editor/recovery.blood](../editor/recovery.blood) | [GUI-EVENT-003 expired world cursor reinstalls only its own authorized snapshot and catches up](../editor/recovery_tests.blood) | The editor installs a fresh snapshot for an expired world cursor. Keep the unaffected stream positions intact when resuming a project subscription. |
| SES-RETRY-006 | recorded (backend, CLI) | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [ipc test_lost_reply_crash_and_writer_resume](../integration/ipc_tests.blood) | [Exact request binding](../engine/scene/transaction_tests.blood) rejects a mismatched digest. [Durable withdrawal](../integration/point_tests.blood) covers explicit revocation and restart. Compare the [storage boundary](../storage/README.md#verification) with authorized receipt recovery after cursor expiry, principal revocation and volatile session replacement. [GUI · lost reply recovery](../editor/client_tests.blood). |
| SES-SCOPE-008 | recorded (backend, CLI) | [engine/live/authored.blood](../engine/live/authored.blood) | [live test_project_code_only_advances_the_authorized_run](../integration/authored_live_tests.blood) | The active build advances the requesting writer's isolated run. Verify the project, live world and other writers stay unchanged on failed input. |
| SES-TYPE-002 | recorded (backend) | [engine/scene/components.blood](../engine/scene/components.blood) | [scene custom components reject malformed commands, forbidden grants and orphaned placement](../engine/scene/components_tests.blood) | Typed components require a Transform. [GUI · Inspector checks](../editor/component_data_tests.blood) keep an invalid draft editable. The [Actor controls](../editor/actor_tests.blood) use the same reviewed batch path. The [CLI · RPC preview](../integration/presets_tests.blood) must retain its pixels after an invalid prop position rejects a whole batch. |
| SES-UNDO-009 | recorded (backend) | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene reversal of another writer is explicit, authorized, exclusive and rechecked on redo](../engine/scene/undo_tests.blood) | [Versioned components](../engine/scene/components_tests.blood) support field-level reversal after restart. [CLI · Undo, Redo, Undo](../integration/workflow_saves_tests.blood) must preserve actor order through an installed save upgrade. Compare histories after an independent write. [GUI · Undo review](../editor/navigation_tests.blood). |
| SES-UNDO-REF-018 | recorded (backend) | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene reversal conflicts on ABA writes, generation changes and incoming references](../engine/scene/undo_tests.blood) | Repeat deletion and recreation with changed outgoing references after a restart. |
| SES-VERIFY-016 | recorded (backend) | [engine/catalog/verification.blood](../engine/catalog/verification.blood) | [SES-VERIFY-016 authored play requires trusted build access and keeps its own build pins](../engine/catalog/verification_tests.blood) | Authored verification needs the recorded source and active build. [Saved recording metadata](../engine/catalog/verification_tests.blood) is available to the trusted owner before activation. Keep metadata access separate from replay authority. |

## CAP-CONTENT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| CONTENT-001 | recorded (backend) | [engine/content/visual.blood](../engine/content/visual.blood) | [CONTENT-001 E2E-ASSET-001 render assets load PNG, OBJ and a material from a published scene](../engine/content/visual_tests.blood) | The published scene resolves PNG, OBJ and material inputs. Compare its asset identities with the manifest after export. |
| CONTENT-003, CONTENT-004 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Moving a source preserves identity. Check that duplicating it allocates a separate identity in the reopened project. |
| CONTENT-002 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [SVC-ANIM-001 CONTENT-002 animation edits invalidate dependent scenes and preserve older poses](../engine/content/animation_tests.blood) | An animation edit invalidates dependent scenes. Check that unrelated products retain their hashes after a clean build. |
| CONTENT-008 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-002 CONTENT-008 CONTENT-019 dependency keys and cache invalidation follow implementation and settings](../engine/content/catalog_tests.blood) | Compare importer settings and implementation revisions with the cache keys for an unchanged source. |
| CONTENT-005, CONTENT-023 | recorded (backend, CLI) | [engine/content/operations.blood](../engine/content/operations.blood) | [content test_missing_dependency_is_historical_only](../integration/content_tests.blood) | Keep the old product available only as history. Confirm an export refuses to substitute that product for a current dependency. |
| CONTENT-006 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-006 normalized outputs are independent of candidate attempts and cache policy](../engine/content/catalog_tests.blood) | Repeat in two clean processes with pinned codecs, locale and file enumeration. Compare diagnostics and fingerprints. |
| CONTENT-007, CONTENT-022 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Compare two on-disk manifests after removing an input, then cold-load on a host without source, display or audio. |
| CONTENT-009, CONTENT-017 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-009 CONTENT-017 CONTENT-020 finite publication conformance and old-reader mutation gate](../engine/content/publication_tests.blood) | Queue a real command across replacement and verify its generation and the catalog event at the world barrier. |
| CONTENT-010, CONTENT-018 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-009 CONTENT-010 CONTENT-017 CONTENT-018 explicit adoption keeps old handles and commands pinned](../engine/content/catalog_tests.blood) | Check each reload policy and handle refresh through the active game and resource cache. |
| CONTENT-011, CONTENT-012 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-011 CONTENT-012 schema migration preserves optional data and resolves cyclic objects](../engine/content/source_tests.blood) | Retain repeated migrations, duplicate-ID rejection, forward references and unknown required field errors for each supported schema. |
| CONTENT-013 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-013 CONTENT-016 CONTENT-021 E2E-ASSET-002 generated candidate refusal, publication race and revocation](../engine/content/catalog_tests.blood) | Repeat case and Unicode alias checks on each actual target filesystem. |
| CONTENT-014 | recorded (backend, CLI) | [cmd/launcher/import.blood](../cmd/launcher/import.blood) | [import_assets test_import_and_publish](../integration/import_assets_tests.blood) | The owner can import a file and [pin generator inputs](../docs/examples/import.md#pin-a-generator-input) by ID and source hash. An explicit rescan covers files approved at startup. Replaced files require fresh approval. Publication remains separate. |
| CONTENT-015 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-011 CONTENT-015 migration errors are typed and leave the document intact](../engine/content/operations_tests.blood) | Exercise missing owners, broken upgrade chains and incompatible versions with an active world still pinned. |
| CONTENT-016 | recorded (backend, CLI) | [engine/content/worker.blood](../engine/content/worker.blood) | [content test_worker_failures_leave_last_good_generation](../integration/content_tests.blood) | Preserve source bytes and the last good generation across worker refusal. Keep worker cleanup separate from publishing a replacement. |
| CONTENT-021 | recorded | [engine/content/operations.blood](../engine/content/operations.blood) | [CONTENT-021 old recipes retain sources for recook but cannot resolve or satisfy a current binding](../engine/content/operations_tests.blood) | Show why a retained source needs a new cook when the current recipe cannot use the old product. |
| CONTENT-019 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-019 pin importer implementation independently of its semantic version](../engine/content/catalog_tests.blood) | Retain cache and dependency traces across an implementation-only change, including a cyclic product graph. Read prior authored meshes under their original importer pin. |
| CONTENT-020 | recorded (backend, CLI) | [engine/content/operations.blood](../engine/content/operations.blood) | [content test_recover_after_import_prepare_and_publication](../integration/content_tests.blood) | Check that active readers finish on their original generation while reopened clients see the committed replacement. |

## CAP-RENDER

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| RENDER-AA-001 | recorded | [engine/render/history.blood](../engine/render/history.blood) | [RENDER-AA-001 camera and surface reprojection, explicit invalidations and history isolation](../engine/render/history_tests.blood) | Exercise every reset reason on a moving camera and record jitter, depth and motion across multiple views. |
| RENDER-AA-002 | recorded | [engine/render/settings.blood](../engine/render/settings.blood) | [RENDER-AA-002 explicit native fallback and strict Final refusal](../engine/render/history_tests.blood) | The software renderer reports the fallback or refuses a strict Final request. **Manual QA** covers the selected hardware. |
| RENDER-CAPTURE-001 | recorded | [engine/render/game_frame.blood](../engine/render/game_frame.blood) | [RENDER-CAPTURE-001 3D gameplay replay catches an actual shot and refuses an unpinned camera](../engine/render/game_frame_tests.blood) | Bind the retained capture to the same camera and product generation displayed in the editor. **Manual QA** covers physical display fidelity. |
| RENDER-COORD-001 | recorded | [engine/render/scene.blood](../engine/render/scene.blood) | [RENDER-COORD-001 supersampling resolves geometry before pixel sprites and UI](../engine/render/history_tests.blood) | Compare exported coordinates, color, depth and pipeline metadata against the displayed target frame. |
| RENDER-GRAPH-001 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-GRAPH-001 invalid access, missing and duplicate production fail before submission](../engine/render/graph_tests.blood) | Swap a pass in a running scene, reject an incompatible same-format replacement and verify no GPU submission. |
| RENDER-GRAPH-002 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-GRAPH-002 off-camera caster survives independent shadow and post replacements](../engine/render/graph_tests.blood) | Trace transient allocations, queue transfers, fences and pass timings during live replacement. |
| RENDER-HEADLESS-001 | recorded | [player/window.blood](../player/window.blood) | [player requires an explicit release and saves only on request](../player/host_tests.blood) | The [player smoke driver](../tests/player/smoke.py) supplies an installed release to an offscreen window. Compare this path with simulation-only execution and the [renderer modes](../engine/render/renderer_tests.blood). **Manual QA** covers physical presentation. |
| RENDER-LIFETIME-001 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-LIFETIME-001 loss and quiescence cancel fences, retain scene and invalidate history](../engine/render/renderer_tests.blood) | Software recovery invalidates stale handles. **Manual QA** covers physical device loss, teardown and recovery during submission. |
| RENDER-SHADER-001 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-SHADER-001 reject a missing CPU artifact, unsupported target or altered bindings](../engine/render/shader_tests.blood) | Validate the target compiler artifacts and reflected bindings before submitting a real device shader. |
| RENDER-SHADER-002 | recorded | [engine/render/shader.blood](../engine/render/shader.blood) | [RENDER-SHADER-002 frozen CPU profile for direct and table post variants](../engine/render/shader_tests.blood) | Measure the same precision and color fixtures across supported shader backends. |
| RENDER-SNAP-001 | recorded | [engine/render/scene.blood](../engine/render/scene.blood) | [RENDER-SNAP-001 extraction owns camera, geometry, tick and pixels](../engine/render/scene_tests.blood) | Extraction preserves camera, geometry and pixels. Compare a retained frame with a later [game camera](../engine/render/game.blood) change to keep picks tied to their original tick. |
| RENDER-SNAP-002 | recorded | [engine/live/render.blood](../engine/live/render.blood) | [isolated run rendering retains its own publication and never bypasses a revoked texture](../engine/live/render_tests.blood) | An isolated run uses its retained publication and rejects revoked textures. Check the lease until the final frame consumer releases it. |

## CAP-PHYS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| PHYS-CAP-001 | recorded (backend) | [engine/gamecode/queries.blood](../engine/gamecode/queries.blood) | [PHYS-CAP-001 code.build reports the adapter selection failure without echoing paths or source](../engine/gamecode/queries_tests.blood) | An unknown adapter stops the build. A known adapter without a requested [static sweep](../engine/gamecode/dynamics_tests.blood) must refuse the tick. Keep untrusted names, source and paths out of that diagnostic. |
| PHYS-EVENT-001 | recorded | [engine/gamecode/dynamics.blood](../engine/gamecode/dynamics.blood) | [workflow test_motion_replay_and_installed_contacts](../integration/workflow_motion_tests.blood) | The [puck](../docs/examples/motion.md) produces contact begin, stay and end across saved turns. Compare membership and ordering under each selected adapter’s tolerances. |
| PHYS-HANDLE-001 | recorded | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-HANDLE-001 stale, cross-world and retired handles](../engine/physics/world_tests.blood) | Repeat creation, retirement and reuse across service restart with an old client handle. |
| PHYS-OBS-001 | recorded | [engine/gamecode/queries.blood](../engine/gamecode/queries.blood) | [PHYS-OBS-001 shots filter the player and distinguish a hidden pillar from the target](../engine/gamecode/queries_tests.blood) | The 3D shot excludes the player and reports the pillar or target. The [Ridge case](../integration/templates_tests.blood) exercises a blocked shot and a hit. Compare the reported target with the displayed reticle. |
| PHYS-SNAPSHOT-001 | recorded | [engine/physics/snapshot.blood](../engine/physics/snapshot.blood) | [PHYS-SNAPSHOT-001 continuation at 0 60 300 600 matches the uninterrupted run](../engine/physics/snapshot_tests.blood) | Exercise portable and native snapshot compatibility across real adapter and build changes. |
| PHYS-TRANSFORM-001 | recorded | [engine/gamecode/dynamics.blood](../engine/gamecode/dynamics.blood) | [motion rejects double writers across systems and exposes only the solved pose to probes](../engine/gamecode/runtime_motion_tests.blood) | A single system controls an actor’s motion for a tick. Probes see the solved pose. Compare [correction metadata](../engine/gamecode/dynamics_tests.blood) with the interpolated frame and the last paused pose. |

## CAP-INPUT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-INPUT-001 | recorded (backend, CLI) | [engine/input/session.blood](../engine/input/session.blood) | [input test_private_inventory_and_terminal](../integration/input_tests.blood) | Virtual controls cover focus, device loss and replay. [Player shortcuts](../player/controls_tests.blood) apply to one window. [Project shortcuts](../editor/authored_tests.blood) last for one private run. **Manual QA** covers physical controllers. |

## CAP-ANIM

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-ANIM-001 | recorded | [engine/render/motion.blood](../engine/render/motion.blood) | [game events move only the selected published instances in live and packaged frames](../engine/render/game_motion_tests.blood) | [Per-actor events](../docs/examples/animation.md) choose a published clip, its local tick and a blend weight. The [CLI case](../integration/animation_tests.blood) covers sampling and revocation. Compare the displayed pose and marker tick. |
| SVC-ANIM-002 | recorded | [engine/gamecode/root_motion.blood](../engine/gamecode/root_motion.blood) | [E2E-RUN-002 published root motion owns one target and marker before simulation and correction](../engine/gamecode/root_motion_tests.blood) | A root request uses the published graph’s displacement and emits one marker per distinct name for that actor and tick. Check that rewinding restores presentation without repeating external effects. |

## CAP-AUDIO

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-AUDIO-001 | recorded | [engine/audio/output.blood](../engine/audio/output.blood) | [bounded output loss preserves phase and shutdown fences a held callback](../engine/audio/output_tests.blood) | The service handles software disconnects. [Player output](../player/sound_tests.blood) keeps earlier clips alive during overlap and rejects late clips after mute. **Manual QA** covers actual device changes and output timing. |
| SVC-AUDIO-002 | recorded | [engine/playback/published.blood](../engine/playback/published.blood) | [playback test_cold_ending](../integration/audio_music_tests.blood) | The game and replay return an offline WAV for the published ending. A [private scene trial](../engine/audio/trial_tests.blood) checks the event, cue binding and 60 Hz sample clock. **Manual QA** covers listening and device changes. |

## CAP-NET

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-NET-001 | recorded | [engine/net/rpc.blood](../engine/net/rpc.blood) | [net test_shared_play](../integration/net_tests.blood) | Two local clients negotiate the invitation and reject a mismatched schema. **Conditional.** Wider network transports need separate authentication and connection policies. |
| SVC-NET-002 | recorded | [engine/net/cooperative.blood](../engine/net/cooperative.blood) | [net test_shared_play](../integration/net_tests.blood) | The host corrects a prediction and both clients converge on the same replay hash. Keep late input distinct from a second accepted tick. |

## CAP-UI

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-UI-001 | recorded (backend, CLI) | [engine/input/player.blood](../engine/input/player.blood) | [input test_private_inventory_and_terminal](../integration/input_tests.blood) | The terminal and inventory expose focus and semantic actions. **Manual QA** covers real screen readers, visible hit areas and text scaling. |

## CAP-SCRIPT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-SCRIPT-001 | recorded | [engine/gamecode/bridge.blood](../engine/gamecode/bridge.blood) | [Scene 2 activates ordered systems and runs the exact authored child in project and package](../engine/gamecode/bridge_tests.blood) | Blood systems opt in to [typed component reads](../engine/gamecode/runtime_tests.blood) and [motion writes](../docs/examples/motion.md#choose-who-moves-an-actor). Keep saved component values tied to the authored scene and reject incompatible replacements. |

## CAP-VERIFY

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| VER-ART-001 | recorded (backend) | [engine/jobs/run.blood](../engine/jobs/run.blood) | [run bundle pins log, ticks and external bytes across reload without replacement](../engine/jobs/run_tests.blood) | Register capture requirements and verify the full retained bundle including errors, samples and excluded lanes. |
| VER-ART-002 | recorded (backend, CLI) | [engine/jobs/retained.blood](../engine/jobs/retained.blood) | [jobs test_replay_retained_bundle_without_uploading_inputs](../integration/jobs_tests.blood) | Retained job inputs support process replay. A [private recording](../integration/recordings_tests.blood) can also survive closing the run and restarting the service. Distinguish an expired input from a replay mismatch. |
| VER-OBS-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-OBS-001 seeded room, unit movement, event order and offscreen object identity](../engine/playback/contract_tests.blood) | Pin numeric comparison and check both event membership and order against an independent trace for each game. |
| VER-OBS-002 | recorded (GUI) | [editor/recovery.blood](../editor/recovery.blood) | [GUI-EVENT-003 expired world cursor reinstalls only its own authorized snapshot and catches up](../editor/recovery_tests.blood) | An expired world cursor triggers resnapshot and catch-up without advancing the project stream. Preserve active authorization before releasing the frozen view. |
| VER-REPLAY-001 | recorded (backend) | [engine/live/replay.blood](../engine/live/replay.blood) | [replay distinguishes event-only divergence from game state changes](../engine/live/replay_tests.blood) | The editor reports the first changed tick and separates state and event differences. [Archive checks](../engine/live/archive_tests.blood) reject a different writer, profile or engine. Retain the original inputs with any divergence report. |
| VER-REPLAY-002 | recorded (backend, CLI) | [engine/live/game.blood](../engine/live/game.blood) | [live test_scene_game_checkpoint_and_spawned_picks](../integration/authored_live_tests.blood) | Rewind restores a game under a fresh observation. The [puck case](../integration/workflow_motion_tests.blood) replays fixed-step motion before installed play. Check incompatible builds before restoration. |
| VER-REPLAY-003 | recorded (backend) | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-015 failure after input staging is bound and leaves no effects](../dev/live/control_tests.blood) | Join the intervention, reversal and failed Step traces with release rejection using the same raw request. |
| VER-REPLAY-004 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-004 VER-REPLAY-005 reject mismatched target, content, schedule, RNG and missing streams](../engine/playback/replay_tests.blood) | Compare builds on a second target and retain the declared bitwise, tolerance or unsupported outcome. |
| VER-REPLAY-005 | recorded (backend) | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-004 VER-REPLAY-005 reject mismatched target, content, schedule, RNG and missing streams](../engine/playback/replay_tests.blood) | A [saved scene recording](../engine/live/archive.blood) requires its original engine, build and retained content for replay. Its owner can still [review removal](../editor/run_recordings_tests.blood) after content expires. Keep missing streams distinct from a replay mismatch. [CLI · retained inputs and recording](../integration/recordings_tests.blood). |
| VER-RUN-001 | recorded (backend, CLI) | [cmd/launcher/play.blood](../cmd/launcher/play.blood) | [workflow test_scene_games](../integration/workflow_games_tests.blood) | The launcher plays both editable games. It can record named actions, reopen the project and [verify a selected tick](../cmd/launcher/recordings.blood). Keep the recording ID and build with reported results. |
| VER-RUN-002 | recorded (backend, CLI) | [engine/live/runs.blood](../engine/live/runs.blood) | [live test_project_and_isolated_run](../integration/live_tests.blood) | The regular CLI queues input and steps a private run. [Authored play](../editor/authored_clock_tests.blood) supports manual and timed turns, pausing at tick 1,024 for recording. Confirm the same retry identity after a lost reply. |
| VER-RUN-003 | recorded (backend) | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-RUN-003 required capability is refused before tick zero](../engine/playback/replay_tests.blood) | Compare the diagnostic and unchanged world through the packaged runner and public CLI. |
| VER-VIS-001 | recorded (backend) | [engine/live/render.blood](../engine/live/render.blood) | [VER-VIS-001 live transforms and exact picks keep the pinned graph and enforce revocations](../engine/live/render_tests.blood) | [Visual capture](../engine/live/visual.blood) binds pixels and picks to the requesting writer, observed tick, build, camera, content, render plan and reset reason. Capture history is disabled. |
| VER-VIS-002 | recorded (backend, CLI) | [cmd/visual/command.blood](../cmd/visual/command.blood) | [workflow test_visual_capture_and_review](../integration/workflow_authoring_tests.blood) | [Review a baseline](../docs/examples/visual.md) with first-difference images. A replacement requires a reason and retains the previous digest. |
| VER-VIS-003 | recorded | [engine/render/visual.blood](../engine/render/visual.blood) | [VER-VIS-003 exact, absolute and relative thresholds, allowed count and object coverage are independent](../engine/render/visual_tests.blood) | The [CLI comparison](../integration/workflow_authoring_tests.blood) reports exact differences, threshold failures and region changes independently. **Research** covers target-specific tolerances. |

## CAP-PERF

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| PERF-01 | recorded | [tools/platform/bench/main.blood](../tools/platform/bench/main.blood) | [test_missing_sample_is_incomplete](../tests/platform/test_check.py) | **Manual QA.** The local collector reports missing observations. Record timings and environment on the intended target before comparing workloads. |
| PERF-02 | recorded | [tools/platform/bench/main.blood](../tools/platform/bench/main.blood) | [test_changed_seed_is_incompatible](../tests/platform/test_check.py) | **Research.** A changed workload invalidates comparisons. Approved baselines and variance limits remain open. |
| PERF-03 | recorded | [tools/platform/bench/main.blood](../tools/platform/bench/main.blood) | [test_unavailable_timing_keeps_independent_observations](../tests/platform/test_check.py) | **Manual QA.** Local CPU spans do not measure GPU completion. Record clock calibration and unavailable lanes on the selected hardware. |
| PERF-04 | pending | [tools/platform/bench/main.blood](../tools/platform/bench/main.blood) | [test_missing_memory_counter_and_false_fallback](../tests/platform/test_check.py) | **Manual QA.** A memory counter alone cannot establish steady-state use. Check repeated load and unload against a declared cache allowance. |
| PERF-05 | recorded | [tools/platform/bench/main.blood](../tools/platform/bench/main.blood) | [PERF-03 PERF-05 PERF-06 bounded capture and explicit fallback preserve gameplay](../tools/platform/bench/main_tests.blood) | **Manual QA.** The software case compares capture and gameplay. Measure overhead separately on the intended device. |
| PERF-06 | recorded | [tools/platform/bench/main.blood](../tools/platform/bench/main.blood) | [PERF-03 PERF-05 PERF-06 bounded capture and explicit fallback preserve gameplay](../tools/platform/bench/main_tests.blood) | **Manual QA.** The software case records a neural-to-spatial fallback. Compare equivalent active settings on the selected device. |

## CAP-QUAL

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| QUAL-01 | recorded (backend, CLI) | [engine/gamecode/compiler.blood](../engine/gamecode/compiler.blood) | [platform test_missing_requirements](../integration/platform_tests.blood) | [Package targets](../engine/delivery/README.md) follow the build host, macOS arm64 or Linux x86-64. Missing toolchains stop the build. **Manual QA** covers setup and Linux runtime behavior. |
| QUAL-02 | recorded | [engine/delivery/requirements.blood](../engine/delivery/requirements.blood) | [export test_release_update_and_rollback](../integration/export_release_tests.blood) | The installer checks capabilities and rejects packages built for another host. Optional audio can fall back to silence. **Manual QA** covers device availability and output. |
| QUAL-03 | recorded | [engine/physics/selection.blood](../engine/physics/selection.blood) | [EXE-BACKEND-002 portable world and the same game operations across selected adapters](../engine/physics/selection_tests.blood) | Both selected adapters consume the same portable 2D and 3D scene. **Conditional.** A portability claim still depends on the capabilities and tolerances of the declared target. |
| QUAL-04 | recorded (backend, CLI) | [engine/delivery/game.blood](../engine/delivery/game.blood) | [export test_installed_scene_and_saved_query](../integration/export_scene_tests.blood) | The installer advances an installed scene and restores saved queries after the authoring directory moves offline. **Manual QA** covers the intended headless environment. |
| QUAL-05 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [QUAL-02 QUAL-05 QUAL-06 QUAL-07 reject missing capabilities and stale software handles](../tools/platform/bench/main_tests.blood) | Software loss and stale-handle checks cover simulated resources. **Manual QA** covers real graphics and audio device loss and recovery. |
| QUAL-06 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-003 rollback removes only provisional registrations in reverse](../engine/schedule/plugins_tests.blood) | Verify native adapters, callbacks and service handles after failed initialization and application shutdown. |
| QUAL-07 | pending | [tools/platform/bench/lifecycle.blood](../tools/platform/bench/lifecycle.blood) | [QUAL-02 QUAL-05 QUAL-06 QUAL-07 reject missing capabilities and stale software handles](../tools/platform/bench/main_tests.blood) | The software lifecycle case exercises resume after loss. **Manual QA** covers application interrupts on each supported device. |
| QUAL-08 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Repeat clean builds including compilation. Retain the normalized files and every declared exception for the target. |
| QUAL-09 | recorded (backend, CLI) | [engine/delivery/install.blood](../engine/delivery/install.blood) | [export test_release_update_and_rollback](../integration/export_release_tests.blood) | The installer handles updates, failed migration and rollback. [Same-name projects](../integration/workflow_saves_tests.blood) must keep separate progress. [Finder setup](../player/setup_tests.blood) separates installation from launch. **Manual QA** covers macOS file selection and the declared driver matrix. |

## CAP-EXPORT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| EXPORT-001 | recorded (backend) | [engine/content/stage.blood](../engine/content/stage.blood) | [EXPORT-001 stage authored dependencies once with a durable scoped receipt](../engine/content/stage_tests.blood) | Staging records dependencies and a scoped receipt. [GUI · Copy release SHA-256](../editor/package_project_tests.blood) rechecks the published manifest, owner and visible panel. Confirm the hash independently before launch. |
| EXPORT-005 | recorded (backend) | [engine/delivery/closure.blood](../engine/delivery/closure.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | The exporter checks product rights and [input credits](../engine/content/custody_tests.blood). A revoked project input can block package export even when the generated source has not changed. |
| EXPORT-002 | recorded (backend) | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-002 and EXPORT-006 model and real publisher agree on every bounded edge](../engine/delivery/publication_tests.blood) | Kill the exporter before and after publication on the target filesystem. Verify receipt recovery and any required signature. |
| EXPORT-003 | recorded (backend) | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-003 workspace preset invocation and session AA leave shipping bytes unchanged](../engine/delivery/presets_tests.blood) | Repeat the isolation comparison in two clean build environments and retain the normalized manifest differences. |
| EXPORT-004 | recorded (backend) | [engine/delivery/closure.blood](../engine/delivery/closure.blood) | [E2E-PROD-001 and EXPORT-004 release update interrupted conversion ambiguity rollback retry and uninstall](../engine/delivery/install_tests.blood) | Compare the full staged and published trees after root removal with the fresh manifest. |
| EXPORT-006 | recorded (backend) | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Race a second real client against export and confirm separate failure, historical output and rights diagnostics. |

## CAP-AGENT-DISC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-DISC-001 | recorded (backend) | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [AG-DISC-001 summary order is stable and the transport controls the available scopes](../engine/catalog/discover_tests.blood) | Compare fresh CLI responses under different grants, including a forged capability request. |
| AG-DISC-002 | recorded (backend) | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [AG-DISC-002 bounded projection, references and context-bound continuation](../engine/catalog/discover_tests.blood) | Exercise oversized entries and cursor changes across byte, depth, identity and scope constraints through RPC. |
| AG-DISC-003 | recorded (backend) | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [AG-DISC-003 retained authorized base produces atomic additions, changes and tombstones](../engine/catalog/discover_tests.blood) | Expire a retained base across restart and verify refusal without guessing removed or renamed operations. |
| AG-DISC-004 | recorded (backend, CLI) | [engine/cli/request.blood](../engine/cli/request.blood) | [ipc test_cli_and_rpc_share_discovery_pages](../integration/ipc_tests.blood) | The release CLI and an independent socket client share catalog continuations and rejection codes. [Typed envelope cases](../engine/catalog/protocol_tests.blood) check protocol fields. |
| AG-READ-001 | recorded (backend) | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene selective inspection reads retained versions and never swaps to the latest revision during paging](../engine/scene/inspect_tests.blood) | The reader holds the requested revision through paging. Keep the editor on that revision until a complete replacement arrives. |
| AG-READ-003 | recorded (backend) | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene history enforces the exact byte budget, detects reset and binds page context](../engine/scene/inspect_tests.blood) | Surface history expiry separately from a changed filter or authorization. Preserve the original query when refreshing a page. |
| AG-READ-002 | recorded (backend) | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene selective projection distinguishes requested, unknown, omitted and redacted fields](../engine/scene/inspect_tests.blood) | Keep omitted, unavailable and redacted values distinct in client displays. Do not expose hidden values when expanding a transaction. |
| AG-READ-004 | recorded (backend, CLI) | [engine/live/observations.blood](../engine/live/observations.blood) | [live test_paused_door_step_and_restart](../integration/live_tests.blood) | A client can inspect the exact earlier pose after Step. Preserve the stale result if a retained observation expires. |

## CAP-AGENT-EDIT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-EDIT-001, AG-EDIT-002 | recorded (backend) | [engine/scene/draft.blood](../engine/scene/draft.blood) | [scene resolves dependencies and preserves repeated writes without reserving IDs](../engine/scene/crud_tests.blood) | Run plans and real batches with forward references, ambiguous selectors and a precommit fault. Verify no leaked IDs. |
| AG-EDIT-003 | recorded (backend) | [engine/scene/draft.blood](../engine/scene/draft.blood) | [scene convenience requests match canonical edits through duplicate move remove and delete](../engine/scene/crud_tests.blood) | Compare CLI and RPC commands on independent project copies with different ID allocations. |
| AG-EDIT-004 | recorded (backend) | [engine/scene/draft.blood](../engine/scene/draft.blood) | [scene references require a published compatible product in the pinned generation](../engine/scene/crud_tests.blood) | Check that stale product references never schedule implicit imports or change an active generation. |
| AG-EDIT-005 | recorded (backend) | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [scene pilot digest binds the writer, scope, catalog, revision, generation and command values](../engine/scene/transaction_tests.blood) | [Custom component discovery](../engine/catalog/components_tests.blood) limits delegated operations and filters restricted events. Recheck the plan’s writer, catalog and project revision after a grant changes. |

## CAP-DEBUG

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-DEBUG-001 | recorded (backend, CLI) | [engine/cli/request.blood](../engine/cli/request.blood) | [ipc test_debug_grant_separation](../integration/ipc_tests.blood) | Inspect the packaged commands and direct backend rejection. Verify absence of privileged registrations, hooks and fallback. |
| AG-DIAG-001 | recorded (backend, CLI) | [dev/diagnostics/dispatch.blood](../dev/diagnostics/dispatch.blood) | [diagnostics test_opt_in_and_protected_retrieval](../integration/diagnostics_tests.blood) | The Debug client retrieves a private capture. Keep inaccessible references out of shared exports and check provenance on the displayed result. |
| AG-DIAG-002 | recorded (backend) | [dev/diagnostics/record.blood](../dev/diagnostics/record.blood) | [AG-DIAG-002 sampling, tick, monotonic expiry and exact byte limits](../dev/diagnostics/dispatch_tests.blood) | Sampling and size limits exist. Retain the instrumentation and perturbation labels when exporting a bounded capture. |

## CAP-SUPPORT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SUPPORT-001 | recorded (backend, CLI) | [engine/support/records.blood](../engine/support/records.blood) | [support test_unwritable_reports_leave_project_results_intact](../integration/support_tests.blood) | Report storage failure preserves the project receipt and discloses missing data. The same suite checks interruption during a write. **Manual QA** covers disk exhaustion and physical power loss. |
| SUPPORT-002 | recorded (GUI) | [editor/support.blood](../editor/support.blood) | [SUPPORT-002 Rune copies only an explicitly confirmed, still accessible frozen report](../editor/support_tests.blood) | A [local report](../engine/support/report.blood) identifies the emitting backend by SHA-256 when available. The editor rechecks access before copying the frozen report. [backend, CLI · report checks](../integration/support_tests.blood) cover restart and revocation. **Manual QA** covers the system clipboard. |

## CAP-JOBS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-JOB-001 | recorded (backend, CLI) | [engine/jobs/changes.blood](../engine/jobs/changes.blood) | [jobs test_job_stream_resumes_without_duplicate_terminals](../integration/jobs_tests.blood) | The [GUI · Rune monitor](../editor/monitor_tests.blood) compares a CLI job and its artifact through reconnect and a stale input. [Profile checks](../engine/jobs/jobs_tests.blood) isolate retries, receipts, artifacts and updates for one writer. |
| AG-JOB-002 | recorded (backend, CLI) | [engine/audio/artifacts.blood](../engine/audio/artifacts.blood) | [jobs test_queued_music_keeps_original_generation_and_enforces_revocation](../integration/job_audio_tests.blood) | Queued music keeps the original inputs and rechecks access. [Draft receipts](../engine/audio/trial_tests.blood) belong to the saving profile. Report an accepted edit separately from a failed or expired derived job. |

## CAP-AGENT-UX

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-UX-001 | recorded | [tools/agent-bench/bench.py](../tools/agent-bench/bench.py) | [accounting test_visible_tokens](../integration/accounting_tests.blood) | [Run a fixture](../tools/agent-bench/README.md) to count discovery, actions, recovery, structured replies and inline artifacts separately. The deterministic tokenizer measures lexical tokens. Model billing is outside this measure. |
| AG-UX-002 | recorded | [tools/agent-bench/evidence.py](../tools/agent-bench/evidence.py) | [accounting test_evidence_is_exclusive_and_revalidated](../integration/accounting_tests.blood) | Private evidence is opt-in for disposable fixtures. Missing evidence leaves comparison incomplete. **Research** covers the useful-field policy and long-term evidence retention. |
| AG-UX-003 | recorded | [engine/cli/response_recovery.blood](../engine/cli/response_recovery.blood) | [AG-UX-003 recovery follows the operation and avoids guessing for unknown codes](../engine/cli/response_tests.blood) | Hints distinguish stale previews, catalog or license issues, uncertain writes, replay and installation failures. The CLI preserves the original code and exit class. **Research** covers diagnostic quality across workflows. |
| AG-UX-004 | recorded | [tools/agent-bench/bench.py](../tools/agent-bench/bench.py) | [accounting test_missing_artifact_and_explicit_diagnosis](../integration/accounting_tests.blood) | The [playback service](../engine/playback/commands.blood) runs both game fixtures. The tool checks manifest, replay and retained artifact hashes. A timed report cannot substitute for gameplay results. |
| AG-UX-005 | recorded | [tools/agent-bench/agent_report.py](../tools/agent-bench/agent_report.py) | [accounting test_independent_comparison](../integration/accounting_tests.blood) | Compare compatible reports offline by token counts, latency, recovery, diagnosis, success and provenance. **Research** covers threshold approval and repeated measurements. |

## CAP-GUI-CMD

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-CMD-001 | recorded | [editor/search.blood](../editor/search.blood) | [GUI-CMD-001 filtered catalog drives every result and local aliases, selection does not run tools](../editor/client_tests.blood) | The named test stops at selection. [Exercise the form](../docs/design/audit/start.md#discover-a-command) by pointer and keyboard against the complete versioned catalog. Compare accepted, denied and stale results with the CLI. Check [one dispatch across native key equivalents, menus and search](../docs/architecture/tooling/workspace-witnesses.md#route-one-command). |
| GUI-CMD-002 | recorded (backend, GUI) | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | The [wire fixture](../editor/rpc_tests.blood) calls the scene handler in process. Compare stale world observations and explicit resubmission with an independent CLI observer. |
| GUI-CMD-003 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-CMD-003 revoking a registered tool retains pinned geometry and clears stale action forms](../editor/client_tests.blood) | Unload a real plugin and check the stale panel, reason and recovery action without changing pinned geometry. |

## CAP-GUI-UX

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-UX-001 | recorded | [editor/launcher.blood](../editor/launcher.blood) | [Launcher output is restricted to local owner grants and requires session confirmation](../editor/launcher_tests.blood) | [Ichor.app](../tools/desktop/macos.sh) bundles the editor, launcher and project service. Choosing another project clears code trust. Session confirmation stays explicit. **Manual QA** covers native dialogs, first launch and service recovery. [Memory-host limits](work.md#coverage-at-the-beta-handoff). |
| GUI-UX-002 | recorded (backend, GUI) | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | The in-process second writer leaves a stale draft. Exercise [same-field comparison](../docs/design/audit/collaboration.md#conflict-and-undo) with a real CLI peer. **Manual QA** covers visible and hidden edits, follow controls and focus after reversal. |
| GUI-UX-003 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-EVENT-006 lost acknowledgement is reconciled with the stored receipt, never resubmitted](../editor/client_tests.blood) | Receipt recovery avoids a second write. Keep actionable stale, expired and denied results visible. **Manual QA** covers recovery usability. |
| GUI-UX-004 | recorded | [editor/search.blood](../editor/search.blood) | [Search by keyboard and pointer reuses Activity, filters commits, preserves zoom and visible draft](../editor/main_tests.blood) | The memory frontend exercises alias search and keyboard access. **Research** covers keystroke and latency targets. |
| GUI-UX-005 | recorded | [editor/navigation.blood](../editor/navigation.blood) | [Activity redo names the original transaction and restores keyboard focus on cancel or close](../editor/navigation_tests.blood) | Canceling a review returns focus to its transaction. Closing a detached panel falls back to Search. **Manual QA** covers end-to-end keyboard, IME, shortcut remapping, reserved keys and screen-reader navigation. Check [host limitations](../docs/design/audit/foundation.md#keyboard-focus-and-accessibility). |
| GUI-UX-006 | recorded | [editor/canvas.blood](../editor/canvas.blood) | [GUI-UX-006 quiet mode keeps focus, identity, error, pending operation and confirmation accessible](../editor/main_tests.blood) | The [scene grid](../editor/viewport_tests.blood) disappears while the selected outline and picks remain. The Rune semantic tree retains the named signals. Quiet mode cannot establish independent Focus, motion, Maximize and OS fullscreen behavior. **Manual QA** covers native screen readers and device settings. [Quiet-mode run](work.md#reopened-recording-and-personal-workspace). |
| GUI-UX-007 | recorded | [editor/brief.blood](../editor/brief.blood) | [GUI-UX-007 copies only the previewed onboarding text and explicitly selected public IDs](../editor/brief_tests.blood) | The agent brief shares the previewed text and explicitly selected public identifiers. A changed target invalidates the preview. **Manual QA** covers clipboard behavior. |
| GUI-UX-008 | recorded | [editor/editor.blood](../editor/editor.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | Run [the monitor scenario](../editor/monitor_tests.blood) with `--monitor` to compare history and job freshness across layouts after reconnect. The [creator scenario](../editor/creator_tests.blood) checks personal graphics settings separately. Inspect the same profile after restarting the desktop. A preset replacement cannot prove switching with retained drafts or one stationary context toolbar. [Offscreen monitor run](work.md#reopened-recording-and-personal-workspace). |

## CAP-GUI-LAYOUT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-LAYOUT-001, GUI-LAYOUT-002 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | [Two equal groups](../docs/design/audit/workspace.md#existing-reducer-and-its-ceiling) cover a smaller model. Require nested split validation, workspace and tab identity, return destinations, invalid moves and recovery of the last complete transaction after interruption. |
| GUI-LAYOUT-003 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Scene and Inspector duplicates have separate panel IDs. The primary project projection is shared. [Scene switching](../editor/scenes.blood) also checks for unfinished local work. Compare camera, selection and cursor state between views after switching. |
| GUI-LAYOUT-004 | recorded | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | The [recovery path](../editor/recovery.blood) waits for fresh authorized snapshots after expiry. Keep duplicated views consistent while a stream is catching up. Check [independent cameras and cursors](../docs/architecture/tooling/workspace-witnesses.md#split-move-and-switch). |
| GUI-LAYOUT-005 | recorded | [editor/navigation.blood](../editor/navigation.blood) | [Activity redo names the original transaction and restores keyboard focus on cancel or close](../editor/navigation_tests.blood) | Opening, detaching and closing Agent Activity select a control within the target window. Bringing another window forward still requires the user. **Manual QA** covers native focus after permission loss, active-pane toolbar transfer, header tabs, all rail placements, keyboard overflow and caret restoration. |
| GUI-LAYOUT-006 | recorded | [editor/transient.blood](../editor/transient.blood) | [GUI-LAYOUT-006 binds activity to one owner and promotes only the panel type](../editor/main_tests.blood) | Agent Activity details belong to one owner. Pinning keeps the panel type, without carrying the selected transaction into the saved profile. Check dismissal on window focus changes. The [Inspector](../docs/design/audit/start.md#pick-and-inspect) still needs avoidance, compact fallback, object pins, stationary edits, safe hiding and [explicit recovery of a stranded card](../docs/architecture/tooling/inspector-continuity.md#hold-unfinished-input). |
| GUI-LAYOUT-007, GUI-LAYOUT-009 | recorded | [editor/profile.blood](../editor/profile.blood) | [Profile fallback retains unrecognized kinds and isolates principals](../editor/layout_tests.blood) | [Schema 1 fallback](../docs/design/audit/workspace.md#persistence-and-test-assumptions) uses memory storage in this test. Restart two principals on disk, migrate layouts and check repair reports, private navigation and [last-session versus named restore and sanitized imports](../docs/architecture/tooling/personal-layouts.md#compare-two-profiles). Test [the migrated window with no origin](../docs/architecture/tooling/workspace-witnesses.md#detach-and-recover). |
| GUI-LAYOUT-008 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | The reducer tests size rejection. **Manual QA.** Remove a monitor during a scale change and check focus, return identity and bounds recovery when starting without that display. |
| GUI-LAYOUT-010 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-CMD-003 revoking a registered tool retains pinned geometry and clears stale action forms](../editor/client_tests.blood) | The plugin test does not import a layout. Check template staging, redaction and Apply against missing field permissions and blocked actions without a capability or project revision change. |
| GUI-LAYOUT-011 | recorded | [editor/diagnostics.blood](../editor/diagnostics.blood) | [GUI-LAYOUT-011 exposes structural health without grant paths, command names or panel data](../editor/main_tests.blood) | The structural report excludes grants, commands and panel payloads. Keep the separate support report under its own review and copy flow. Check both for [recovery markers](../docs/architecture/tooling/draft-recovery.md#kill-and-reopen). |
| GUI-LAYOUT-012 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-LAYOUT-012 access loss purges protected history, drafts, selections, and personal workspace](../editor/client_tests.blood) | Reconnect as a different principal and check queued deliveries and private subscriptions before the first frame. Test read revocation during [private draft recovery](../docs/architecture/tooling/draft-recovery.md#offer-recovery). |
| GUI-LAYOUT-013 | recorded | [editor/exit.blood](../editor/exit.blood) | [GUI-LAYOUT-013 End session and generic server.stop require the same live owner review](../editor/exit_tests.blood) | The [editor project scenario](../editor/authored_tests.blood) confirms owner shutdown over IPC. Reopening from the CLI verifies the saved game recording. [Secondary Close](../docs/design/audit/workspace.md#detach-and-return) appends tabs to the first group. **Manual QA** covers origin return, last-window closure, unsaved input and physical display changes. [Owner shutdown run](work.md#reopened-recording-and-personal-workspace). [Private score checks](work.md#linux-dev-continuation) exercise tab ownership. [In-memory warnings](../docs/design/audit/workspace.md#what-survives-a-process-exit) cannot qualify unsaved draft recovery after process loss. |
| GUI-LAYOUT-014 | recorded | [editor/editor.blood](../editor/editor.blood) | [GUI-LAYOUT-014 two windows zoom independently and never write to saved layout or service](../editor/zoom_tests.blood) | [Model only](../docs/design/audit/workspace.md#what-zoom-proves). The filter skips siblings in the [schema 1 layout](../editor/layout.blood). Reopen [both Maximize paths](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip) on native windows for stationary dividers, exact restore, draft, focus, offscreen edit and saved bytes. |

## CAP-GUI-EVENT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-EVENT-001, GUI-EVENT-002, GUI-EVENT-004 | recorded | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Repeat ordering, envelope and duplicate-mismatch cases on observation and lifecycle streams as well as project transactions. |
| GUI-EVENT-003 | recorded | [editor/recovery.blood](../editor/recovery.blood) | [GUI-EVENT-003 expired world cursor reinstalls only its own authorized snapshot and catches up](../editor/recovery_tests.blood) | The editor replaces an expired world snapshot and catches up independently. Check that a simultaneously changed authorization still yields a consistent view. |
| GUI-EVENT-007 | recorded | [editor/recovery.blood](../editor/recovery.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional monitor scenario resumes project, world and available job streams behind a frozen view. Keep the fallback for a service without job.changes explicit. |
| GUI-EVENT-005 | recorded | [editor/graphics.blood](../editor/graphics.blood) | [GUI-EVENT-005 only the latest camera view survives a bounded, contiguous preview span](../editor/recovery_tests.blood) | Contiguous camera previews can coalesce. Keep edits, retained observations and terminal job outcomes outside that path. |
| GUI-EVENT-006 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-EVENT-006 lost acknowledgement is reconciled with the stored receipt, never resubmitted](../editor/client_tests.blood) | Race remote edits, dropped replies and retries across actual processes. Distinguish an unrelated revision from a same-field change. Preserve the draft and one attributed outcome. [Music model receipts](../editor/draft_music_tests.blood) follow the originating editor across a workspace move. Repeat [both choices after a second save](../docs/architecture/tooling/workspace-witnesses.md#select-pin-and-resolve). [Kill during Apply](../docs/architecture/tooling/draft-recovery.md#if-apply-was-in-flight) requires independent editor and service observations. |
| GUI-EVENT-008 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-LAYOUT-012 access loss purges protected history, drafts, selections, and personal workspace](../editor/client_tests.blood) | Inject delayed old-epoch events after revocation and verify no stale delta or secret reappears. Race a delayed private checkpoint with purge. |
| GUI-EVENT-009 | recorded | [editor/projection.blood](../editor/projection.blood) | [GUI-EVENT-009 selection is never redirected by stale contextual feedback](../editor/recovery_tests.blood) | A stale cue leaves explicit selection alone. Verify selection clearing and generation-safe object pins across deletion, recreation and unrelated activity. |
| GUI-EVENT-010 | recorded | [editor/activity.blood](../editor/activity.blood) | [GUI-EVENT-010 GUI-EVENT-011 SES-CONVERGE-012 100 edits, 1000 previews and five outcomes keep the active draft](../editor/activity_tests.blood) | [Cursor checks](../editor/projection_tests.blood) and [Linux model run](work.md#linux-dev-continuation). **Manual QA.** Check default-off and scoped Follow, focus, motion preferences and [five job results without automatic opens](../docs/architecture/tooling/canvas-contract-map.md#job-results-without-interruption) during the burst. Keep extended timing measurements separate from functional checks. |
| GUI-EVENT-011 | recorded | [editor/activity.blood](../editor/activity.blood) | [GUI-EVENT-010 GUI-EVENT-011 SES-CONVERGE-012 100 edits, 1000 previews and five outcomes keep the active draft](../editor/activity_tests.blood) | [Cursor checks](../editor/projection_tests.blood) and [Linux model run](work.md#linux-dev-continuation). The editor retains transaction and job history separately. Verify [attempt, artifact and terminal parity](../docs/design/audit/play.md#diagnose-a-failure) on explicit review. [Movement markers](../editor/viewport_tests.blood) require both ancestor transforms, including across a batch. Check that expiry, denial and resync markers never surface an unauthorized payload. |
| GUI-EVENT-012 | recorded | [editor/authored.blood](../editor/authored.blood) | [Game HUD and dynamic actors follow the private frame and request the game camera](../editor/authored_tests.blood) | Rewind refuses the old observation epoch. The optional [project scenario](../editor/smoke.py) restores the HUD and scene, then renders a fresh frame. Check repeated effects separately. **Manual QA** covers device loss. |
| GUI-EVENT-013 | recorded (backend, GUI) | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Attempt direct panel mutation and verify every write passes catalog validation and idempotency checks. Compare [pinned inputs in `live_world`](../docs/design/audit/play.md#which-game-is-advancing) with the proposed preview. |
| GUI-EVENT-014 | recorded (GUI) | [editor/streams.blood](../editor/streams.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional monitor scenario compares the recovered view with an independent client. Compare redacted fields and diagnostics at matching watermarks before claiming full parity. |

## CAP-CODE-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-CODE-001 | recorded (GUI) | [editor/launcher.blood](../editor/launcher.blood) | [New projects select a known template and freeze it during review](../editor/launcher_tests.blood) | The editor offers Starter, Empty 2D, Empty 3D, 2D dungeon and 3D arena. [Empty projects](../engine/gamecode/templates_blank_tests.blood) include editable movement and interaction. The [backend, CLI · launcher case](../integration/workflow_trust_tests.blood) reopens a trusted project. |
| E2E-CODE-002 | recorded (GUI) | [editor/builds.blood](../editor/builds.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional project scenario builds, activates and plays an isolated release. Check [backend, CLI · delayed compilation](../integration/build_wait_tests.blood) and [lost reply recovery](../cmd/launcher/build_tests.blood) separately. A [failed physics selection](../engine/gamecode/queries_tests.blood) returns a scoped diagnostic. Check that a failed rebuild leaves the previous build available. |
| E2E-CODE-003 | pending | [engine/gamecode/project.blood](../engine/gamecode/project.blood) | [gamecode test_build_reconcile_and_restart](../integration/gamecode_tests.blood) | The current build profile restarts from an activated catalog. The case recovers a lost activation reply, rejects a stale candidate and checks a compile error. **Conditional.** State-preserving hot reload requires B-02, B-04 and B-06. No profile for that path is qualified. |
| E2E-CODE-004 | recorded (backend, CLI) | [dev/source_debug/debugger.blood](../dev/source_debug/debugger.blood) | [test_source_debug](../tests/source_debug/check.py) | The Debug CLI binds and steps a protected child. [Exact source location](../dev/source_debug/control_tests.blood) checks line drift and preserves the previous binding. Compare the LLDB 18 code-symbol fallback with a typed LLDB function. [Host limits](../tests/source_debug/README.md) include denied launches and absent local-variable records. An unavailable local is distinct from a readable value. |
| E2E-CODE-005 | recorded (backend) | [engine/gamecode/bridge.blood](../engine/gamecode/bridge.blood) | [Scene 2 activates ordered systems and runs the exact authored child in project and package](../engine/gamecode/bridge_tests.blood) | The same compiled game runs in project and package. [Native calls](../engine/gamecode/bridge.blood) share a deadline across a batch. Check release exclusions against the development symbol store. |

## CAP-ASSET-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-ASSET-001 | recorded (backend, CLI) | [engine/content/custody.blood](../engine/content/custody.blood) | [content test_project_input_custody](../integration/content_tests.blood) | [Generated assets](../docs/examples/import.md#pin-a-generator-input) pin project input revisions, hashes and credits. [Signal Ridge](../integration/workflow_games_tests.blood) packages the derivative and its credits without the input texture or generator settings. |
| E2E-ASSET-002 | recorded (backend) | [engine/content/custody.blood](../engine/content/custody.blood) | [E2E-ASSET-002 custody rejects invalid references atomically and revokes retained derivatives](../engine/content/custody_tests.blood) | A stale digest fails before adoption in the [CLI · 3D upgrade](../integration/workflow_games_tests.blood). Adopted results retain their input revision. Revocation blocks derived releases. [Legacy inputs](../docs/examples/import.md#pin-a-generator-input) with ambiguous references need review and reimport. |

## CAP-RUN-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-RUN-001 | recorded (GUI) | [editor/authored.blood](../editor/authored.blood) | [authored clock waits for presentation, clears stale presses and protects the last recordable tick](../editor/authored_clock_tests.blood) | In Build and play the clock waits for the current frame, clears timed presses on focus loss and pauses at tick 1,024. Paused Step must use the authored idle binding or offer focus alone. The [installed player](../player/controls_tests.blood) also supports timed and manual turns. Compare assigned ticks with replay. |
| E2E-RUN-002 | recorded | [engine/gamecode/dynamics.blood](../engine/gamecode/dynamics.blood) | [workflow test_motion_replay_and_installed_contacts](../integration/workflow_motion_tests.blood) | [Root motion](../engine/gamecode/root_motion_tests.blood) hands a published pose and marker to simulation. A correction resets interpolation in the captured frames. Check [thin-wall contacts](../tests/physics/fast_body.blood) after replay and installed play in both dimensions. [Camera history](../engine/render/game_history_tests.blood) follows the actor and attachment. |
| E2E-RUN-003 | recorded | [engine/net/replay.blood](../engine/net/replay.blood) | [net test_shared_play](../integration/net_tests.blood) | The invited player predicts movement and replays a correction with one host intent. **Conditional.** Physical network loss and transport timing depend on the declared multiplayer profile. |
| E2E-RUN-004 | recorded | [engine/input/sound.blood](../engine/input/sound.blood) | [E2E-RUN-004 potion focus and private offline intent share one occurrence across retry, redraw and replay](../engine/input/session_tests.blood) | [Player observations](../integration/input_tests.blood) include the occurrence and focus. Intent timing follows current content rights. **Manual QA** covers physical output, voice loss and reconnect. |
| E2E-RUN-005 | recorded (backend, CLI) | [engine/live/audio.blood](../engine/live/audio.blood) | [audio test_authored_steps_and_installed_history](../integration/footsteps_tests.blood) | Concurrent authored runs keep distinct sound and visual generations across a fallback change. Closure expires the session and world pin. New rights checks still apply. [Animation](../engine/animation/publication_tests.blood) has separate adoption coverage. |
| E2E-RUN-006 | recorded (GUI) | [editor/run_recordings.blood](../editor/run_recordings.blood) | [Inspect and verify the pinned run, bind only verified tick events, discard one reviewed ID](../editor/run_recordings_tests.blood) | The [Rune project scenario](../editor/smoke.py) saves a rewind, closes the run and verifies the same recording ID, final state and ordered event hashes as the regular CLI. Reconnection and revocation have separate coverage. [Recording comparison](work.md#reopened-recording-and-personal-workspace). [backend, CLI · recording checks](../integration/recordings_tests.blood). |

## CAP-FRONTEND

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-FOUND-001 | recorded | [editor/theme.blood](../editor/theme.blood) | [GUI-FOUND-001 Inspector and Assets keep focused text, caret, semantics and typed intent across appearance changes](../editor/theme_tests.blood) | Repeat theme, scale, input, focus, contrast and authored color checks on two live workspaces. Native accessibility and visual review remain open. |
| E2E-UI-001 | recorded (GUI) | [editor/launcher.blood](../editor/launcher.blood) | [Launcher output is restricted to local owner grants and requires session confirmation](../editor/launcher_tests.blood) | Compare [backend, CLI · reopen](../integration/launcher_tests.blood) and [editor session](../editor/host_tests.blood) identity, catalog and authorized viewport. Memory picker and typed paths need a real host repeat. [Private frame and game camera](../editor/authored_tests.blood) and [separate install and launch review](../player/setup_tests.blood) cover different journeys. [Launcher and typed fallback runs](work.md#coverage-at-the-beta-handoff). |
| E2E-UI-002 | pending | [engine/ipc/grants.blood](../engine/ipc/grants.blood) | [reject forged, stale and revoked capabilities even with matching peer UID](../engine/ipc/transport_tests.blood) | **Conditional.** The local protected transport covers local grants only. Remote profiles require authentication, revocation and recovery from lost replies. |
| E2E-UI-003 | recorded (GUI) | [editor/monitor.blood](../editor/monitor.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional capture scenario compares editor and CLI artifact digests. The monitor scenario checks stale output. Keep the original camera and revision visible during a concurrent edit. |
| E2E-UI-004 | recorded (GUI) | [editor/main.blood](../editor/main.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional editor scenario detaches a duplicate view and recovers a missing upload. **Manual QA** covers [native handles, surface recreation, Close to origin and monitor loss](../docs/architecture/tooling/workspace-witnesses.md#detach-and-recover). |

## CAP-PRODUCT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-PROD-001 | recorded (backend, CLI) | [engine/delivery/install.blood](../engine/delivery/install.blood) | [export test_release_update_and_rollback](../integration/export_release_tests.blood) | The [3D upgrade](../integration/workflow_games_tests.blood) resumes tick nine and restores the earlier save on rollback. The 2D case checks failed reference mapping. [Show export in Finder](../editor/package_project_copy.blood) rechecks a local release. [Player setup](../player/setup_tests.blood) requires a trusted hash and a new installation folder. Use the CLI for updates. **Manual QA** covers Finder. |

## CAP-SOUND

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SOUND-001 | recorded (backend, CLI) | [engine/audio/authoring.blood](../engine/audio/authoring.blood) | [audio test_stems_rights_cancellation_and_package_link](../integration/audio_package_tests.blood) | The CLI edits layers, rejects missing takes and links a cooked cue. The [GUI · editor](../editor/music_layers_tests.blood) keeps private layer changes and solo playback through conflicting saves. |
| SOUND-002 | recorded (backend) | [engine/audio/authoring.blood](../engine/audio/authoring.blood) | [SOUND-002 adoption requires the original writer, digest and source across a restart](../engine/audio/authoring_tests.blood) | [GUI · Original takes](../editor/music_take_tests.blood) check the complete preparation size, exact bytes and candidate identity before adoption. **Conditional.** External generation requires permission, attribution and an offline path. |
| SOUND-003 | recorded (backend) | [engine/audio/mixer.blood](../engine/audio/mixer.blood) | [offline fixture SOUND-001/003 door timing and gain cross block boundaries, stale captures fail](../engine/audio/mixer_tests.blood) | Compare the dry cue and gameplay intent at the opening tick. **Manual QA** covers start, stop and voice release on an actual device. |
| SOUND-004 | recorded (backend, CLI) | [engine/audio/routes.blood](../engine/audio/routes.blood) | [audio test_surface_sequences_have_isolated_history](../integration/footsteps_tests.blood) | [Footsteps](../docs/examples/footsteps.md) use the authored surface and an explicit fallback. A [process case](../integration/footsteps_tests.blood) compares the chosen sequence across audition, private play and three installed launches. |
| SOUND-005 | recorded (GUI) | [editor/music_refresh.blood](../editor/music_refresh.blood) | [SOUND-005 the Music panel retains a private gain through an external edit and rejects late playback](../editor/music_tests.blood) | The Music panel shows another writer's saved layer gain alongside the private edit. It offers reapply or use saved and refuses late playback. **Manual QA** covers focus and audible behavior. [Earlier gain conflict run](work.md#music-and-offscreen-editor-checks). [backend, CLI · saved layer and gain](../integration/audio_package_tests.blood). |
| SOUND-006 | recorded | [engine/audio/link.blood](../engine/audio/link.blood) | [SOUND-006 cold published scene roots play exactly the linked cues with only reachable obligations](../engine/audio/authoring_tests.blood) | The release carries linked products and notices. The [macOS player](../player/sound_tests.blood) starts muted, mixes up to 32 linked effects per tick and allows four concurrent clips. **Manual QA** covers audible overlap, mute and recovery. |

## CAP-POINT-TELL

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-EDIT-006 | recorded (backend, CLI) | [engine/point/authored.blood](../engine/point/authored.blood) | [authored test_private_replay_correction](../integration/recordings_tests.blood) | A verified event identifies the scene, tick, emitter and ordinal. Correction keeps the instruction and updates the recipient's view. [Grant checks](../engine/point/authored_tests.blood) require an exact delegated profile. Discard invalidates the reference. [Earlier authored process check](work.md#music-and-offscreen-editor-checks). [Committed outcomes](../engine/point/point_tests.blood) distinguish expiry from withdrawal. |
| GUI-UX-009 | recorded | [editor/speech.blood](../editor/speech.blood) | [GUI-UX-009 Denied, malformed, cancelled and stale speech leave typing available](../editor/speech_tests.blood) | A creator can point to a scene object or [verified event](../editor/run_recordings_tests.blood). Typing remains available after cancellation or denial. **Manual QA** covers [on-device dictation](../tools/speech/README.md), consent and correction. The [packaging run](work.md#desktop-packaging-and-launcher) exercised no microphone or consent prompt. [Recipient and device checks](creator-workflows.md#point--tell) remain open. |

## CAP-PLAYABLE-PREVIEW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| VER-RUN-004 | recorded (backend, CLI) | [engine/preview/game.blood](../engine/preview/game.blood) | [game test_interactive_draft](../integration/draft_tests.blood) | Game trials step an exact template against both scenes and apply only the reviewed edit. [Geometry trials](../engine/preview/actors_tests.blood) compare collisions without game rules. Check the live session against its independent control after discard. [Paired trial run](work.md#private-trials-and-victory-events). |
| SES-PREVIEW-024 | recorded (backend) | [engine/preview/game.blood](../engine/preview/game.blood) | [private game rechecks the active exact build and rolls back a failed candidate tick](../engine/preview/game_tests.blood) | Trusted owner access, scene, build, source and content must still match. Changed [source](../integration/draft_tests.blood) blocks stepping, rendering and acceptance. [CLI · Recovery cases](../integration/preview_tests.blood) cover discard, revocation and lost replies. [GUI · reviewed acceptance](../editor/trial_tests.blood). [Terminal receipts](../engine/preview/accept_tests.blood) recheck withdrawal before replay. |
| GUI-UX-010 | recorded | [editor/trial_game.blood](../editor/trial_game.blood) | [VER-RUN-004 GUI-UX-010 Compare a template interaction and accept only the reviewed edit](../editor/trial_tests.blood) | The inspector offers a doorway or a [supported template trial](../docs/design/audit/collaboration.md#try-before-accepting). This test uses in-process dispatch. The paired views share inputs and keep saves private. **Manual QA** covers restoring focus, camera, layout and draft. [Trial scope](work.md#private-trials-and-victory-events) and [manual checks](creator-workflows.md#playable-previews). |

## CAP-MUSIC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-ASSET-003 | recorded (backend, CLI) | [engine/audio/transactions.blood](../engine/audio/transactions.blood) | [audio test_private_draft_forks_one_level_with_reversible_selection](../integration/audio_draft_tests.blood) | Acceptance creates the new source and selects it for one event. [Profile guards](../engine/audio/trial_tests.blood) cover the private source, audio and decision receipts. Compare saved and active selections after a failed cook. |
| E2E-RUN-007 | recorded (backend, CLI) | [engine/audio/trial.blood](../engine/audio/trial.blood) | [audio test_authored_victory_trial](../integration/audio_draft_tests.blood) | A [60 Hz scene victory](../engine/audio/README.md#try-a-victory-from-build-and-play) can trigger the private ending before acceptance. Verification distinguishes other events at the same tick. Compare [published gameplay](../integration/audio_music_tests.blood) and leased voices across activation. [Victory data comparison](work.md#private-trials-and-victory-events). |
| GUI-UX-011 | recorded (GUI) | [editor/music_trial.blood](../editor/music_trial.blood) | [Music resolves only the selected authored victory while its recording remains accessible](../editor/music_trial_tests.blood) | **Listen at scene victory** uses an exact event from a live or saved recording. The [Music panel](../editor/music_tests.blood) rejects stale results after a selection or profile change. **Manual QA** covers listening to the draft and release. [Offscreen checks](work.md#music-and-offscreen-editor-checks) and [remaining listening checks](creator-workflows.md#music-authoring). [backend, CLI · victory trial](../integration/audio_draft_tests.blood). |

## CAP-AUTHORING

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AUTHOR-001 | recorded (backend, CLI) | [engine/author/transaction.blood](../engine/author/transaction.blood) | [AUTHOR-001 source-edit-v1 CLI writers race and resume their RPC receipt after restart](../integration/author_tests.blood) | Requalify the integrated service and client for lost replies, competing writers, history and revocation in every source domain. |
| AUTHOR-002 | recorded (backend, CLI) | [engine/author/blocks.blood](../engine/author/blocks.blood) | [AUTHOR-002 source-recovery-v1 kills the authority after install and reopens with the old root](../integration/author_blocks_tests.blood) | Rerun the [block quota regression](../engine/author/blocks_tests.blood). Exercise multi-block reversal, interrupted publication and restoration of a closed database with all retained blocks. |

## CAP-TERRAIN

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| TERRAIN-001 | recorded (backend) | [engine/terrain/stroke.blood](../engine/terrain/stroke.blood) | [TERRAIN-001 terrain-seam-v1 swept ridge, retrace, lower, flatten and immutable smoothing](../engine/terrain/stroke_tests.blood) | Complete ordinary source commands, pinned neighbor checks, publication, rebuild, undo and service restart. |
| TERRAIN-002 | recorded | [engine/terrain/grid.blood](../engine/terrain/grid.blood) | [TERRAIN-002 streamed terrain-seam-v1 edits four out of 65536 tiles with the same samples](../engine/terrain/stroke_tests.blood) | Integrate the streamed product with collision and rendering. Compare actual seam samples during tile residency changes and a cold launch. |
| TERRAIN-003 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Dragging a nested handle converts screen motion to a reviewed local draft and rejects stale frames](../editor/viewport_tests.blood) | Compare the 11 brush footprint and slope before and after a stroke. Exercise cancel, conflicting edits and rendered seam checks. |

## CAP-MESH

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| MESH-001 | recorded (backend, CLI) | [engine/mesh/topology.blood](../engine/mesh/topology.blood) | [MESH-001 competing shared and forked rail gestures can publish only one result](../integration/mesh_tests.blood) | [Caps and boundary bridges](../engine/mesh/topology_tests.blood), [two-writer process run](work.md#linux-dev-continuation). Recheck full repair, normals, UVs and publication on the integrated importer. Keep S05 and native gestures separate. |
| MESH-002 | recorded | [engine/mesh/publication.blood](../engine/mesh/publication.blood) | [MESH-002 cook both ownership cases, reject failed publication, retain pins and verify cold bundle rays](../engine/mesh/publication_tests.blood) | Check two live instances after failed and successful publication and compare against a cold player launch. |
| MESH-WORKSPACE-001 | recorded | [editor/mesh.blood](../editor/mesh.blood) | [MESH-WORKSPACE-001 typed actions preserve both drafts across Scene and Mesh and reject destructive Close](../editor/authoring_tests.blood) | Repeat S05 in a running Mac window, including recovery, competing writes, pointer capture and both unfinished contexts. |
| MESH-003 | recorded | [editor/mesh_gesture.blood](../editor/mesh_gesture.blood) | [MESH-003 mesh element selection, drag cancellation and frozen 0.04 m drag reject obsolete release](../editor/mesh_tests.blood) | Require S05 and compare 18 element picks, extrusion, rejection, Apply and recovery against live Rune captures. |

## CAP-SPRITE

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SPRITE-001 | recorded (backend) | [engine/sprite/source.blood](../engine/sprite/source.blood) | [SPRITE-001 sprite-shore-crab-v1 raw swatches, masked four-connected fill and visible source over](../engine/sprite/source_tests.blood) | Exercise service import, rights, sheet export, undo and restart through both ordinary clients. Verify paired product revocation and playback. |
| SPRITE-002 | pending | [engine/render/authored.blood](../engine/render/authored.blood) | [published animated atlas keeps actor identity, tick and product across capture and playback](../engine/render/authored_tests.blood) | Check exact frame selection, transparent pixels and adoption of the edited atlas and clip together in play and package. |
| SPRITE-003 | pending | [editor/assets.blood](../editor/assets.blood) | [Animation imports retain graph bytes and scoped rights without texture options](../editor/assets_tests.blood) | Compare 19 at pixel zoom. Exercise selection, layer and frame edits, loop preview, cancellation and conflict recovery. |

## CAP-TEXTURE

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| TEXTURE-001 | pending | [engine/texture/brush.blood](../engine/texture/brush.blood) | [TEXTURE-001 swept and spaced brushes carry residual distance and apply opacity once](../engine/texture/brush_tests.blood) | Local brush and seam round trips exercised. Finish mesh and scene authority, channel publication, seam painting and service clients. |
| TEXTURE-002 | pending | [engine/render/authored.blood](../engine/render/authored.blood) | [published OBJ samples UVs in perspective and packaged playback preserves colors and picks](../engine/render/authored_tests.blood) | Check painted material samples, padding, packed channels and old versus adopted products in a cold package. |
| TEXTURE-003 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Dragging a nested handle converts screen motion to a reviewed local draft and rejects stale frames](../editor/viewport_tests.blood) | Compare 20 across size and color changes, hull and UV views. Check cancel, failed publication and recovery after UV changes. |

## CAP-CINEMA

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| CINEMA-001 | pending | [engine/animation/publication.blood](../engine/animation/publication.blood) | [animation test_beacon](../integration/animation_tests.blood) | Clip publication lacks a sequence. Exercise typed shot and track edits, dependency pins, rights, reversal and reopen. |
| CINEMA-002 | pending | [engine/render/history.blood](../engine/render/history.blood) | [RENDER-AA-001 camera and surface reprojection, explicit invalidations and history isolation](../engine/render/history_tests.blood) | Test camera authority, pose and sample timing, seeks, replay, interruption and handoff in the published sequence and installed game. |
| CINEMA-003 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Viewport frame binds revision, view and camera. Feedback never changes hit testing or capture.](../editor/viewport_tests.blood) | Compare 29 on both sides of cuts and during scrub. Verify track edits and recovery, late previews and separate audio evidence. |
