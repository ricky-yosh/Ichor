# Implementation references by contract

The [matrix](matrix.md) links each acceptance ID to a group below. This index
uses source and test declarations at `3730187d991c04a273a73d890f930cc768d592ca`.
Links open the checkout. The [work log](work.md) records actual runs.
Use the [evidence rules](evidence.md) before making a verified claim.

### Try the beta

Follow [Getting started](../docs/getting-started.md) to create, reopen and
close a private project. The [editor guide](../editor/README.md) covers
scene editing, asset imports, Play, Point & Tell and playable trials.
The regular client can inspect a running world and start an isolated run.
Reopening a project requires explicit trust before compiling its code.

### Remaining feature work

- **Project play.** The [Play panel](../editor/game.blood) starts the two
  seeded games. [Opening the authored scene](../engine/live/open.blood) and
  [running a trusted build](../engine/gamecode/project.blood) use separate
  operations. Connect the edited scene, selected build and published assets
  so creators can play what they edited and compare it with the export.
- **Music.** The [CLI case](../tests/audio/check.py) edits, reopens and
  auditions a phrase offline and changes the ending for one level. Creators
  still need editor controls for composition, audible audition and choosing
  the revision heard during play.
- **Recovery.** The [editor](../editor/monitor.blood) follows world activity
  and polls selected jobs. Restore consistent authorized state after a
  disconnect, including expired cursors and unresolved writes.
- **Private authoring.** Point & Tell supports typed instructions and target
  correction. Speech still needs explicit permission and a typed path when
  microphone access is denied. Keep diagnostics free of grants and private
  player or project data.

### Reading the references

- **recorded** means the named test exercises at least part of the behavior.
- **pending** points to related work. A direct check is missing from this
  record. A pending test reference alone does not establish a missing feature.

In the last column, **Beta** marks feature gaps. **Manual QA** covers real
devices and hands-on checks. **Conditional** applies only to the named
profile or capability. **Research** covers benchmarks and thresholds. Other
entries describe focused checks or open details of the owner assertion.
Keep automated checks focused on core behavior, data integrity, permissions
and privacy. Use occasional end-to-end smoke checks for the affected
workflows. Leave physical power
loss, actual displays and projectors, hardware-specific testing and extended
benchmarks for [manual QA](../tools/platform/README.md#manual-beta-checks).

Run `python3 PROGRESS/tools/implementation.py` to check the references.
The optional offscreen editor cases use [the smoke driver](../editor/smoke.py)
with the scenario named in the row. Without that setup the test declaration
alone says nothing about native interaction. No row establishes a passing
run, approved fixture or qualified target.

## CAP-ECS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| ECS-CHANGE-001, ECS-MUT-002 | recorded | [engine/ecs/transform.blood](../engine/ecs/transform.blood) | [ECS-MUT-002 ECS-CHANGE-001 reject stale writes and report semantic changes](../engine/ecs/world_tests.blood) | Repeat against session revisions from two writers and compare field identities after reload. |
| ECS-COMP-001 | recorded | [engine/ecs/world.blood](../engine/ecs/world.blood) | [ECS-COMP-001 descriptors retain type, field and vector constraint in JSON](../engine/ecs/world_tests.blood) | Compare descriptor constraints with the public RPC schema and a typed query. |
| ECS-COMP-002, ECS-EVENT-001 | recorded | [engine/ecs/edit.blood](../engine/ecs/edit.blood) | [ECS-COMP-002 ECS-EVENT-001 one structural barrier publishes stable command order and immutable reads](../engine/ecs/edit_tests.blood) | Observe a reader across a mixed spawn and removal barrier. Replay under varied worker completion order. |
| ECS-ID-001, ECS-ID-003 | recorded | [engine/ecs/query.blood](../engine/ecs/query.blood) | [ECS-ID-001 ECS-ID-003 rename, reparent, duplicate and file move retain durable references](../engine/ecs/relations_tests.blood) | Repeat the persisted hierarchy round trip through the project service and inspect remapped references. |
| ECS-ID-002 | recorded | [engine/ecs/world.blood](../engine/ecs/world.blood) | [ECS-ID-002 exact placement and nested override lookup remap forward references](../engine/ecs/relations_tests.blood) | Discover both placements through an authorized client and reject stale overrides. |
| ECS-ID-004 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Reimport changed bytes after the move and resolve the original scene reference. |
| ECS-MUT-001 | recorded | [engine/ecs/edit.blood](../engine/ecs/edit.blood) | [ECS-MUT-001 late invalid values and foreign links roll back all effects including event allocation](../engine/ecs/edit_tests.blood) | Check the same typed rejections and event cursor through the process boundary. |
| ECS-OBS-001 | recorded | [engine/ecs/edit.blood](../engine/ecs/edit.blood) | [ECS-OBS-001 every safe-point field is checked after simulation advances without a revision](../engine/ecs/edit_tests.blood) | Race a real world step against an edit and compare the accepted and rejected observations. |
| ECS-OWN-001, ECS-REL-001 | recorded | [engine/ecs/relations.blood](../engine/ecs/relations.blood) | [ECS-OWN-001 ECS-REL-001 reject references to descendants, detach and cascade in key order](../engine/ecs/relations_tests.blood) | Retain the deletion order, cycle policy and cross-world refusals for the selected descriptor set. |
| ECS-QUERY-001 | recorded | [engine/ecs/query.blood](../engine/ecs/query.blood) | [ECS-QUERY-001 component, relationship and singleton projections survive storage reordering](../engine/ecs/world_tests.blood) | Compare the same semantic keys on each claimed storage backend. |
| ECS-SCHED-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-DET-001 exact integer reductions report first divergent tick](../engine/schedule/executor_tests.blood) | Extend the integer comparison to a game command log with conflicting writes. Verify rejection or ordering and compare contract-visible results between serial and parallel runs. |
| ECS-SCHED-002 | recorded | [engine/schedule/plan.blood](../engine/schedule/plan.blood) | [EXE-SCHED-002 and EXE-SCHED-004 shared reads, write conflicts and opaque isolation](../engine/schedule/plan_tests.blood) | Exercise exclusive access with native work in flight. Verify that a declaration alone cannot permit overlapping world mutation. |
| ECS-SNAP-001 | recorded | [engine/ecs/query.blood](../engine/ecs/query.blood) | [ECS-SNAP-001 semantic snapshots remap live handles](../engine/ecs/world_tests.blood) | Record a diagnostic round trip after a process restart with independent handle allocation. |
| ECS-WORLD-001 | recorded | [engine/ecs/world.blood](../engine/ecs/world.blood) | [ECS-WORLD-001 foreign, retired, reused and rebased handles never resolve](../engine/ecs/edit_tests.blood) | Check stale handles after a full service restart and world recreation. |

## CAP-EXEC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| EXE-BACKEND-001 | recorded | [engine/schedule/backend.blood](../engine/schedule/backend.blood) | [EXE-BACKEND-001 reject missing requirements and undeclared fallbacks](../engine/schedule/backend_tests.blood) | Check negotiation before world creation and retain the reported dimensions and optional fallback. |
| EXE-BACKEND-002 | pending | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-HANDLE-001 stale, cross-world and retired handles](../engine/physics/world_tests.blood) | **Conditional.** The reference adapter has local handle checks. Units, ordering and event semantics need a shared fixture for any additional claimed adapter. |
| EXE-BACKEND-003 | recorded | [engine/schedule/backend.blood](../engine/schedule/backend.blood) | [EXE-BACKEND-003 extensions need a declared version and matching schemas](../engine/schedule/backend_tests.blood) | Exercise namespaced extension discovery and refusal through a real client. |
| EXE-BACKEND-004 | recorded | [engine/schedule/backend.blood](../engine/schedule/backend.blood) | [EXE-BACKEND-004 portable headers and pinned native snapshots](../engine/schedule/backend_tests.blood) | Restore matching and mismatched snapshots against the actual backend binaries. |
| EXE-BARRIER-001 | recorded | [engine/schedule/barrier.blood](../engine/schedule/barrier.blood) | [EXE-BARRIER-001 structural writes apply once in admission order across lost replies](../engine/schedule/barrier_tests.blood) | Repeat queue, stale rejection and lost replies with two processes at a live barrier. |
| EXE-CONCUR-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-DET-001 exact integer reductions report first divergent tick](../engine/schedule/executor_tests.blood) | Pin the backend and build. Repeat with a game command log and retain the state and event comparison for each tick. |
| EXE-DET-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-DET-001 exact integer reductions report first divergent tick](../engine/schedule/executor_tests.blood) | Declare the supported determinism boundary. Check input order and external commands through the same seeded run. |
| EXE-OBS-001 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-OBS-001 pause, one live Step, then bounded isolated ticks with per-system trace](../engine/schedule/executor_tests.blood) | Record capability status and timing provenance beside the ordered trace on the selected host. |
| EXE-PLUGIN-001, EXE-PLUGIN-004 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-001 and EXE-PLUGIN-004 verify independent provenance before loading](../engine/schedule/plugins_tests.blood) | Test dependency and trust failures against the actual module loader before activation. |
| EXE-PLUGIN-002 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-002 scoped callbacks tasks and actual scheduled game execution](../engine/schedule/plugins_tests.blood) | Observe each lifecycle transition twice and attempt execution after quiescence. |
| EXE-PLUGIN-003 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-003 rollback removes only provisional registrations in reverse](../engine/schedule/plugins_tests.blood) | Retain cleanup evidence with pending callbacks, resources and a failing native initializer. |
| EXE-SCHED-001 | recorded | [engine/schedule/plan.blood](../engine/schedule/plan.blood) | [EXE-SCHED-001 graph order and set dependencies ignore registration order](../engine/schedule/plan_tests.blood) | Capture graph edge reasons for a project containing user systems and extension sets. |
| EXE-SCHED-002 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-SCHED-002 access checks and failed callbacks discard provisional state](../engine/schedule/executor_tests.blood) | Exercise undeclared access with overlapping native callbacks and verify publication remains atomic. |
| EXE-SCHED-003 | recorded | [engine/schedule/plan.blood](../engine/schedule/plan.blood) | [EXE-SCHED-003 reject ambiguous and cross-phase dependency graphs](../engine/schedule/plan_tests.blood) | Trace all four contexts across a live frame and check read visibility. |
| EXE-SCHED-004 | recorded | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-CONCUR-001 EXE-SCHED-004 worker rendezvous precedes opaque caller-thread reduction](../engine/schedule/executor_tests.blood) | Check the lane and reason in exported diagnostics. Exercise a native callback with other world access in flight. |
| EXE-TIME-001 | recorded | [engine/schedule/clock.blood](../engine/schedule/clock.blood) | [EXE-TIME-001 paused maintenance and single live step](../engine/schedule/clock_tests.blood) | Compare the wall, simulation and frame clocks during a live pause and one retried Step. |
| EXE-TIME-002 | recorded | [engine/schedule/clock.blood](../engine/schedule/clock.blood) | [EXE-TIME-002 catch-up limit and exact carry under both overload policies](../engine/schedule/clock_tests.blood) | Record both overload policies during sustained host stalls. |

## CAP-SESSION

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SES-ATOMIC-019 | recorded | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [scene CLI precommit rollback and unarmed control](../verification/pilot_tests.blood) | The process fixture compares an injected precommit failure with an unarmed control. Keep this focused rollback check. **Manual QA** covers physical power loss. |
| SES-CATALOG-013 | recorded | [engine/catalog/registry.blood](../engine/catalog/registry.blood) | [SES-CATALOG-013 every definition has a unique target, valid examples and a closed schema](../engine/catalog/protocol_tests.blood) | Compare generated OpenRPC, CLI help and client types. Reject an incompatible schema change in CI. |
| SES-CHECKPOINT-014 | recorded | [engine/live/transactions.blood](../engine/live/transactions.blood) | [SES-CHECKPOINT-014 incompatible source pins and fabricated observations cannot restore](../engine/live/world_tests.blood) | Compare the post-restore revision and event through both clients and reject an observation as a checkpoint. |
| SES-CONFLICT-005 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Repeat the two-client race with restricted changed paths and a lost reply. |
| SES-CONVERGE-012 | recorded | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Compare live editor and CLI after reconnect, redaction and a paused door edit before Step. |
| SES-CURSOR-021, SES-EVENT-004 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Stall preview delivery during edit, Undo and Redo. Compare both clients and retained audit IDs. |
| SES-DEBUG-011 | recorded | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-011 ordinary control denial and named override](../dev/live/control_tests.blood) | Pair the traced override with the identical raw request on a packaged release. Confirm refusal without any immediate or later effect. |
| SES-DEBUG-015 | recorded | [dev/live/control.blood](../dev/live/control.blood) | [test_paused_door_step_and_restart](../tests/live/check.py) | The CLI case covers a failed physics step, a lost reply and a restart. Keep the edit, observer and simulation clock aligned when adding live controls. |
| SES-DISC-001 | recorded | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [SES-DISC-001 source gating and delegated task binding constrain raw access and discovery](../engine/catalog/protocol_tests.blood) | Compare ordinary and privileged catalogs and inspect actual shipping registrations. |
| SES-OBS-017 | recorded | [engine/live/transactions.blood](../engine/live/transactions.blood) | [SES-OBS-017 stale observation after Step at the same revision](../dev/live/control_tests.blood) | Submit stale and fresh world edits through the ordinary CLI at the same revision. |
| SES-PREVIEW-020 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [test_release_update_and_rollback](../tests/export/check.py) | Current-only export refuses an intervening edit. Historical output keeps its pinned hash and stale label. Preserve the same distinction when content is republished. |
| SES-PREVIEW-023 | recorded | [editor/graphics.blood](../editor/graphics.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional creator scenario covers a one-off Final preview and a private preset save. Keep cancellation and refusal independent of project and export settings. |
| SES-READ-003 | recorded | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene selective inspection reads retained versions and never swaps to the latest revision during paging](../engine/scene/inspect_tests.blood) | Check field revisions against the matching snapshot when another writer changes the same object. |
| SES-REDACT-022 | recorded | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene scoped history conceals private occurrences, hidden siblings, and unavailable endpoints before paging](../engine/scene/inspect_tests.blood) | Retain hidden-history checks through cursor expiry and permission changes. Compare the editor projection with the authorized RPC view. |
| SES-REDO-010 | recorded | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene undo and redo preserve unrelated fields and append attributed events](../engine/scene/undo_tests.blood) | Race retries, revoked authority and a fresh edit across two clients. Check event counts and history. |
| SES-RESUME-007 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [scene retry survives retention expiry and a restored authority without reexecuting](../engine/scene/retention_tests.blood) | Reconnect from a valid watermark and require a fresh snapshot before resubscribing after expiry. |
| SES-RETRY-006 | recorded | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [test_lost_reply_crash_and_writer_resume](../tests/ipc/check.py) | Repeat after cursor expiry, principal revocation and volatile session replacement. |
| SES-SCOPE-008 | recorded | [engine/live/open.blood](../engine/live/open.blood) | [test_project_and_isolated_run](../tests/live/check.py) | Project edits enter the world on explicit open. Keep returning changes from a run to the project a separate reviewed operation. |
| SES-TYPE-002 | recorded | [engine/rpc.blood](../engine/rpc.blood) | [command boundaries keep exact IDs and reject ambiguous parameters](../engine/rpc_tests.blood) | Exercise unknown paths, invalid field types and no-change observations across all public operations. |
| SES-UNDO-009 | recorded | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene reversal of another writer is explicit, authorized, exclusive and rechecked on redo](../engine/scene/undo_tests.blood) | Race two authorized reversals and compare histories for the owner, the agent and a read-only observer. |
| SES-UNDO-REF-018 | recorded | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene reversal conflicts on ABA writes, generation changes and incoming references](../engine/scene/undo_tests.blood) | Repeat deletion and recreation with changed outgoing references after a restart. |
| SES-VERIFY-016 | recorded | [engine/catalog/verification.blood](../engine/catalog/verification.blood) | [test_create_edit_reopen](../tests/launcher/check.py) | The reopened project exposes verification pins for game.run. Check artifact schemas and grant filtering when exposing additional operations. |

## CAP-CONTENT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| CONTENT-001, CONTENT-003, CONTENT-004 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Route texture import, move and duplicate through two clients. Verify the persisted scene still selects the original ID. |
| CONTENT-002, CONTENT-008 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-002 CONTENT-008 CONTENT-019 dependency keys and cache invalidation follow implementation and settings](../engine/content/catalog_tests.blood) | Repeat settings and source changes on a cold cache and compare untouched product hashes. |
| CONTENT-005, CONTENT-023 | recorded | [engine/content/operations.blood](../engine/content/operations.blood) | [test_missing_dependency_is_historical_only](../tests/content/check.py) | Keep the old product available only as history. Confirm an export refuses to substitute that product for a current dependency. |
| CONTENT-006 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-006 normalized outputs are independent of candidate attempts and cache policy](../engine/content/catalog_tests.blood) | Repeat in two clean processes with pinned codecs, locale and file enumeration. Compare diagnostics and fingerprints. |
| CONTENT-007, CONTENT-022 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Compare two on-disk manifests after removing an input, then cold-load on a host without source, display or audio. |
| CONTENT-009, CONTENT-017 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-009 CONTENT-017 CONTENT-020 finite publication conformance and old-reader mutation gate](../engine/content/publication_tests.blood) | Queue a real command across replacement and verify its generation and the catalog event at the world barrier. |
| CONTENT-010, CONTENT-018 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-009 CONTENT-010 CONTENT-017 CONTENT-018 explicit adoption keeps old handles and commands pinned](../engine/content/catalog_tests.blood) | Check each reload policy and handle refresh through the active game and resource cache. |
| CONTENT-011, CONTENT-012 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-011 CONTENT-012 schema migration preserves optional data and resolves cyclic objects](../engine/content/source_tests.blood) | Retain repeated migrations, duplicate-ID rejection, forward references and unknown required field errors for each supported schema. |
| CONTENT-013 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-013 CONTENT-016 CONTENT-021 E2E-ASSET-002 generated candidate refusal, publication race and revocation](../engine/content/catalog_tests.blood) | Repeat case and Unicode alias checks on each actual target filesystem. |
| CONTENT-014 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-014 dropped events converge by hashing regular files at startup](../engine/content/operations_tests.blood) | Restart the file watcher after dropped events and compare with an uninterrupted run. |
| CONTENT-015 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-011 CONTENT-015 migration errors are typed and leave the document intact](../engine/content/operations_tests.blood) | Exercise missing owners, broken upgrade chains and incompatible versions with an active world still pinned. |
| CONTENT-016 | recorded | [engine/content/worker.blood](../engine/content/worker.blood) | [test_worker_failures_leave_last_good_generation](../tests/content/check.py) | Preserve source bytes and the last good generation across worker refusal. Keep worker cleanup separate from publishing a replacement. |
| CONTENT-021 | recorded | [engine/content/operations.blood](../engine/content/operations.blood) | [CONTENT-021 old recipes retain sources for recook but cannot resolve or satisfy a current binding](../engine/content/operations_tests.blood) | Show why a retained source needs a new cook when the current recipe cannot use the old product. |
| CONTENT-019 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-019 pin importer implementation independently of its semantic version](../engine/content/catalog_tests.blood) | Retain cache and dependency traces across an implementation-only change, including a cyclic product graph. |
| CONTENT-020 | recorded | [engine/content/operations.blood](../engine/content/operations.blood) | [test_recover_after_import_prepare_and_publication](../tests/content/check.py) | Check that active readers finish on their original generation while reopened clients see the committed replacement. |

## CAP-RENDER

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| RENDER-AA-001 | recorded | [engine/render/history.blood](../engine/render/history.blood) | [RENDER-AA-001 camera and surface reprojection, explicit invalidations and history isolation](../engine/render/history_tests.blood) | Exercise every reset reason on a moving camera and record jitter, depth and motion across multiple views. |
| RENDER-AA-002 | recorded | [engine/render/settings.blood](../engine/render/settings.blood) | [RENDER-AA-002 explicit native fallback and strict Final refusal](../engine/render/history_tests.blood) | Repeat a capability loss on target. Verify that the client exposes the fallback or refuses Final without presenting a frame. |
| RENDER-CAPTURE-001 | recorded | [engine/render/game_frame.blood](../engine/render/game_frame.blood) | [RENDER-CAPTURE-001 3D gameplay replay catches an actual shot and refuses an unpinned camera](../engine/render/game_frame_tests.blood) | Bind the retained capture to the same camera and product generation displayed in the editor. **Manual QA** covers physical display fidelity. |
| RENDER-COORD-001 | recorded | [engine/render/scene.blood](../engine/render/scene.blood) | [RENDER-COORD-001 supersampling resolves geometry before pixel sprites and UI](../engine/render/history_tests.blood) | Compare exported coordinates, color, depth and pipeline metadata against the displayed target frame. |
| RENDER-GRAPH-001 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-GRAPH-001 invalid access, missing and duplicate production fail before submission](../engine/render/graph_tests.blood) | Swap a pass in a running scene, reject an incompatible same-format replacement and verify no GPU submission. |
| RENDER-GRAPH-002 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-GRAPH-002 off-camera caster survives independent shadow and post replacements](../engine/render/graph_tests.blood) | Trace transient allocations, queue transfers, fences and pass timings during live replacement. |
| RENDER-HEADLESS-001 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-HEADLESS-001 no graph, validation, offscreen and host-presented frames](../engine/render/renderer_tests.blood) | Run display-free and native window modes on their respective hosts and inspect actual resource creation. |
| RENDER-LIFETIME-001 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-LIFETIME-001 loss and quiescence cancel fences, retain scene and invalidate history](../engine/render/renderer_tests.blood) | Software recovery invalidates stale handles. **Manual QA** covers physical device loss, teardown and recovery during submission. |
| RENDER-SHADER-001 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-SHADER-001 reject a missing CPU artifact, unsupported target or altered bindings](../engine/render/shader_tests.blood) | Validate the target compiler artifacts and reflected bindings before submitting a real device shader. |
| RENDER-SHADER-002 | recorded | [engine/render/shader.blood](../engine/render/shader.blood) | [RENDER-SHADER-002 frozen CPU profile for direct and table post variants](../engine/render/shader_tests.blood) | Measure the same precision and color fixtures across supported shader backends. |
| RENDER-SNAP-001 | recorded | [engine/render/scene.blood](../engine/render/scene.blood) | [RENDER-SNAP-001 extraction owns camera, geometry, tick and pixels](../engine/render/scene_tests.blood) | Mutate the live world while a native frame is in flight and compare the pinned pixels. |
| RENDER-SNAP-002 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-SNAP-002 reload between extraction and completion never aliases pinned bytes](../engine/render/renderer_tests.blood) | Capture the paused door before Step and trace generation leases through native fence completion. |

## CAP-PHYS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| PHYS-CAP-001 | recorded | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-CAP-001 named rejection and opt-in fallback](../engine/physics/world_tests.blood) | Compare CLI and editor diagnostics before tick zero and repeat on each nominated adapter. |
| PHYS-EVENT-001 | recorded | [engine/physics/step.blood](../engine/physics/step.blood) | [PHYS-EVENT-001 compound seam, sensor and contact visibility](../engine/physics/world_tests.blood) | Register begin, stay and end membership with tolerances and order rules for each adapter. |
| PHYS-HANDLE-001 | recorded | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-HANDLE-001 stale, cross-world and retired handles](../engine/physics/world_tests.blood) | Repeat creation, retirement and reuse across service restart with an old client handle. |
| PHYS-OBS-001 | recorded | [engine/physics/query.blood](../engine/physics/query.blood) | [PHYS-OBS-001 nearest filtered segment, shape and overlap](../engine/physics/query_tests.blood) | Compare tick and phase against an independently sampled observation during a barrier change. |
| PHYS-SNAPSHOT-001 | recorded | [engine/physics/snapshot.blood](../engine/physics/snapshot.blood) | [PHYS-SNAPSHOT-001 continuation at 0 60 300 600 matches the uninterrupted run](../engine/physics/snapshot_tests.blood) | Exercise portable and native snapshot compatibility across real adapter and build changes. |
| PHYS-TRANSFORM-001 | recorded | [engine/live/kinematics.blood](../engine/live/kinematics.blood) | [test_paused_door_step_and_restart](../tests/live/check.py) | The observer sees the old pose before Step and the new pose after one committed tick. Compare the rendered door against the same observation. |

## CAP-INPUT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-INPUT-001 | recorded | [engine/input/frame.blood](../engine/input/frame.blood) | [SVC-INPUT-001 loss neutralizes only its device once and held returns require neutral](../engine/input/frame_tests.blood) | Keep a held press scoped to its original owner. **Manual QA** covers hardware disconnects while a modal owns input. |

## CAP-ANIM

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-ANIM-001 | recorded | [engine/animation/player.blood](../engine/animation/player.blood) | [SVC-ANIM-001 fixed samples and dominant clip boundary](../engine/animation/player_tests.blood) | Compare the pinned boundary pose and events through a real asset reload in two running instances. |
| SVC-ANIM-002 | recorded | [engine/animation/handoff.blood](../engine/animation/handoff.blood) | [SVC-ANIM-002 60 Hz kinematic target then simulated pose in both dimensions](../engine/animation/handoff_tests.blood) | Carry the handoff through a rendered rewind. Check history reset and external effect suppression. |

## CAP-AUDIO

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-AUDIO-001 | recorded | [engine/audio/output.blood](../engine/audio/output.blood) | [bounded output loss preserves phase and shutdown fences a held callback](../engine/audio/output_tests.blood) | The bounded output queue handles software disconnects. **Manual QA** covers physical device changes and callback timing with live audio. |
| SVC-AUDIO-002 | recorded | [engine/audio/mixer.blood](../engine/audio/mixer.blood) | [offline fixture SVC-AUDIO-002 play and audition produce the same dry samples](../engine/audio/mixer_tests.blood) | Pin offline sample tolerances and distinguish the null trace from actual output on each supported backend. |

## CAP-NET

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-NET-001 | recorded | [engine/net/session.blood](../engine/net/session.blood) | [SVC-NET-001 both sides reject mismatches before creating replication state](../engine/net/session_tests.blood) | Repeat mismatched handshakes and unauthorized mutation against separate peers on the claimed transport. |
| SVC-NET-002 | recorded | [engine/net/replica.blood](../engine/net/replica.blood) | [SVC-NET-002 E2E-RUN-003 dropped input corrects prediction and defers audio until confirmation](../engine/net/replica_tests.blood) | Repeat duplication, loss and reordering on live peers and replay retained packets offline. |

## CAP-UI

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-UI-001 | recorded | [engine/input/ui.blood](../engine/input/ui.blood) | [SVC-UI-001 consumed confirm stays masked across close, loss and another player's press](../engine/input/ui_tests.blood) | Compare localized roles, focus and held input through the same inventory flow on an accessible device. |

## CAP-SCRIPT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-SCRIPT-001 | recorded | [engine/gamecode/module.blood](../engine/gamecode/module.blood) | [SVC-SCRIPT-001 fixed behavior registers atomically with the engine scheduler](../engine/gamecode/scheduler_tests.blood) | Load the compiled project on a new process and verify incompatible registration leaves no live systems. |

## CAP-VERIFY

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| VER-ART-001 | recorded | [engine/jobs/run.blood](../engine/jobs/run.blood) | [run bundle pins log, ticks and external bytes across reload without replacement](../engine/jobs/run_tests.blood) | Register capture requirements and verify the full retained bundle including errors, samples and excluded lanes. |
| VER-ART-002 | recorded | [engine/jobs/retained.blood](../engine/jobs/retained.blood) | [test_replay_retained_bundle_without_uploading_inputs](../tests/jobs/check.py) | Retained inputs support process replay. Keep missing inputs and expired artifacts distinct from replay mismatches. |
| VER-OBS-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-OBS-001 seeded room, unit movement, event order and offscreen object identity](../engine/playback/contract_tests.blood) | Pin numeric comparison and check both event membership and order against an independent trace for each game. |
| VER-OBS-002 | recorded | [engine/live/observations.blood](../engine/live/observations.blood) | [VER-OBS-002 exact observation catchup, expiry and resnapshot are independent of transactions](../engine/live/observations_tests.blood) | Preserve the separate transaction cursor when a world observer must resnapshot. Connect the recovery path to the editor. |
| VER-REPLAY-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-001 VER-OBS-001 report first divergence even if the last state matches](../engine/playback/replay_tests.blood) | Retain the original recording, per-tick differences and error classification for the complete replay corpus. |
| VER-REPLAY-002 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-002 pinned checkpoint at zero, early, middle and late ticks](../engine/playback/replay_tests.blood) | Repeat each declared checkpoint class with compatible, altered and missing inputs through the actual runner. |
| VER-REPLAY-003 | recorded | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-015 failure after input staging is bound and leaves no effects](../dev/live/control_tests.blood) | Join the intervention, reversal and failed Step traces with release rejection using the same raw request. |
| VER-REPLAY-004 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-004 VER-REPLAY-005 reject mismatched target, content, schedule, RNG and missing streams](../engine/playback/replay_tests.blood) | Compare builds on a second target and retain the declared bitwise, tolerance or unsupported outcome. |
| VER-REPLAY-005 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-004 VER-REPLAY-005 reject mismatched target, content, schedule, RNG and missing streams](../engine/playback/replay_tests.blood) | Drop individual external streams and stored product generations during replay and require refusal before live substitution. |
| VER-RUN-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-RUN-001 E2E-RUN-002 ramp, pillar occlusion and target damage on the assigned shots](../engine/playback/game_tests.blood) | Run the two reference games headlessly from pinned project inputs and retain the process results. |
| VER-RUN-002 | recorded | [engine/live/runs.blood](../engine/live/runs.blood) | [test_project_and_isolated_run](../tests/live/check.py) | The ordinary CLI queues and steps a private run without touching play. Expose that same authored run from the editor. |
| VER-RUN-003 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-RUN-003 required capability is refused before tick zero](../engine/playback/replay_tests.blood) | Compare the diagnostic and unchanged world through the packaged runner and public CLI. |
| VER-VIS-001 | recorded | [engine/render/visual.blood](../engine/render/visual.blood) | [VER-VIS-001 actual camera, temporal dependencies and active Final recipe](../engine/render/visual_tests.blood) | Retain the selected recipe, effective settings and camera with saved captures. **Manual QA** covers target display output. |
| VER-VIS-002 | recorded | [engine/render/visual.blood](../engine/render/visual.blood) | [VER-VIS-002 keep first diff after reconvergence and require reason and manifest revision](../engine/render/visual_tests.blood) | Expose the first differing frame and baseline replacement reason to the reviewer of a failed capture. |
| VER-VIS-003 | recorded | [engine/render/visual.blood](../engine/render/visual.blood) | [VER-VIS-003 exact, absolute and relative thresholds, allowed count and object coverage are independent](../engine/render/visual_tests.blood) | Show pixel and semantic failures separately in retained results. **Research** covers target-specific tolerances. |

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
| QUAL-01 | recorded | [engine/gamecode/compiler.blood](../engine/gamecode/compiler.blood) | [test_missing_requirements](../tests/platform/package.py) | Missing compiler and unsupported capability cases refuse the build. **Manual QA** covers toolchain setup and packaging on the intended target. |
| QUAL-02 | pending | [engine/render/renderer.blood](../engine/render/renderer.blood) | [QUAL-02 QUAL-05 QUAL-06 QUAL-07 reject missing capabilities and stale software handles](../tools/platform/bench/main_tests.blood) | The software adapter rejects a missing capability. Connect that negotiation to installed package requirements. **Manual QA** covers real device fallback. |
| QUAL-03 | pending | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-CAP-001 named rejection and opt-in fallback](../engine/physics/world_tests.blood) | **Conditional.** A single reference adapter cannot establish portability. Compare a second adapter only for a profile that claims it. |
| QUAL-04 | recorded | [engine/delivery/closure.blood](../engine/delivery/closure.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Run the package without display or audio devices in a clean environment and retain the fixed-tick output. |
| QUAL-05 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [QUAL-02 QUAL-05 QUAL-06 QUAL-07 reject missing capabilities and stale software handles](../tools/platform/bench/main_tests.blood) | Software loss and stale-handle checks cover simulated resources. **Manual QA** covers real graphics and audio device loss and recovery. |
| QUAL-06 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-003 rollback removes only provisional registrations in reverse](../engine/schedule/plugins_tests.blood) | Verify native adapters, callbacks and service handles after failed initialization and application shutdown. |
| QUAL-07 | pending | [tools/platform/bench/lifecycle.blood](../tools/platform/bench/lifecycle.blood) | [QUAL-02 QUAL-05 QUAL-06 QUAL-07 reject missing capabilities and stale software handles](../tools/platform/bench/main_tests.blood) | The software lifecycle case exercises resume after loss. **Manual QA** covers application interrupts on each supported device. |
| QUAL-08 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Repeat clean builds including compilation. Retain the normalized files and every declared exception for the target. |
| QUAL-09 | recorded | [engine/delivery/install.blood](../engine/delivery/install.blood) | [E2E-PROD-001 and EXPORT-004 release update interrupted conversion ambiguity rollback retry and uninstall](../engine/delivery/install_tests.blood) | Repeat on the release candidate across the supported OS and driver matrix. Audit launch, undeclared files and user data. |

## CAP-EXPORT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| EXPORT-001, EXPORT-005 | recorded | [engine/delivery/closure.blood](../engine/delivery/closure.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Independently inventory rare roots, fallback products, rights and incompatible recipes for the release tuple. |
| EXPORT-002 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-002 and EXPORT-006 model and real publisher agree on every bounded edge](../engine/delivery/publication_tests.blood) | Kill the exporter before and after publication on the target filesystem. Verify receipt recovery and any required signature. |
| EXPORT-003 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-003 workspace preset invocation and session AA leave shipping bytes unchanged](../engine/delivery/presets_tests.blood) | Repeat the isolation comparison in two clean build environments and retain the normalized manifest differences. |
| EXPORT-004 | recorded | [engine/delivery/closure.blood](../engine/delivery/closure.blood) | [E2E-PROD-001 and EXPORT-004 release update interrupted conversion ambiguity rollback retry and uninstall](../engine/delivery/install_tests.blood) | Compare the full staged and published trees after root removal with the fresh manifest. |
| EXPORT-006 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Race a second real client against export and confirm separate failure, historical output and rights diagnostics. |

## CAP-AGENT-DISC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-DISC-001 | recorded | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [AG-DISC-001 summary order is stable and the transport controls the available scopes](../engine/catalog/discover_tests.blood) | Compare fresh CLI responses under different grants, including a forged capability request. |
| AG-DISC-002 | recorded | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [AG-DISC-002 bounded projection, references and context-bound continuation](../engine/catalog/discover_tests.blood) | Exercise oversized entries and cursor changes across byte, depth, identity and scope constraints through RPC. |
| AG-DISC-003 | recorded | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [AG-DISC-003 retained authorized base produces atomic additions, changes and tombstones](../engine/catalog/discover_tests.blood) | Expire a retained base across restart and verify refusal without guessing removed or renamed operations. |
| AG-DISC-004 | recorded | [engine/cli/request.blood](../engine/cli/request.blood) | [AG-DISC-004 JSON-RPC round trip preserves results, cursors and typed errors](../engine/catalog/protocol_tests.blood) | Compare the real CLI executable with a second RPC client across cursors, errors and catalog changes. |
| AG-READ-001 | recorded | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene selective inspection reads retained versions and never swaps to the latest revision during paging](../engine/scene/inspect_tests.blood) | The reader holds the requested revision through paging. Keep the editor on that revision until a complete replacement arrives. |
| AG-READ-003 | recorded | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene history enforces the exact byte budget, detects reset and binds page context](../engine/scene/inspect_tests.blood) | Surface history expiry separately from a changed filter or authorization. Preserve the original query when refreshing a page. |
| AG-READ-002 | recorded | [engine/scene/inspect.blood](../engine/scene/inspect.blood) | [scene selective projection distinguishes requested, unknown, omitted and redacted fields](../engine/scene/inspect_tests.blood) | Keep omitted, unavailable and redacted values distinct in client displays. Do not expose hidden values when expanding a transaction. |
| AG-READ-004 | recorded | [engine/live/observations.blood](../engine/live/observations.blood) | [test_paused_door_step_and_restart](../tests/live/check.py) | A client can inspect the exact earlier pose after Step. Preserve the stale result if a retained observation expires. |

## CAP-AGENT-EDIT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-EDIT-001, AG-EDIT-002 | recorded | [engine/scene/draft.blood](../engine/scene/draft.blood) | [scene resolves dependencies and preserves repeated writes without reserving IDs](../engine/scene/crud_tests.blood) | Run plans and real batches with forward references, ambiguous selectors and a precommit fault. Verify no leaked IDs. |
| AG-EDIT-003 | recorded | [engine/scene/draft.blood](../engine/scene/draft.blood) | [scene convenience requests match canonical edits through duplicate move remove and delete](../engine/scene/crud_tests.blood) | Compare CLI and RPC commands on independent project copies with different ID allocations. |
| AG-EDIT-004 | recorded | [engine/scene/draft.blood](../engine/scene/draft.blood) | [scene references require a published compatible product in the pinned generation](../engine/scene/crud_tests.blood) | Check that stale product references never schedule implicit imports or change an active generation. |
| AG-EDIT-005 | recorded | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [scene pilot digest binds the writer, scope, catalog, revision, generation and command values](../engine/scene/transaction_tests.blood) | Race a second authorized process against the approved plan and repeat after product replacement. |

## CAP-DEBUG

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-DEBUG-001 | recorded | [engine/cli/request.blood](../engine/cli/request.blood) | [test_debug_grant_separation](../tests/ipc/check.py) | Inspect the packaged commands and direct backend rejection. Verify absence of privileged registrations, hooks and fallback. |
| AG-DIAG-001 | recorded | [dev/diagnostics/dispatch.blood](../dev/diagnostics/dispatch.blood) | [test_opt_in_and_protected_retrieval](../tests/diagnostics/check.py) | The Debug client retrieves a private capture. Keep inaccessible references out of shared exports and check provenance on the displayed result. |
| AG-DIAG-002 | recorded | [dev/diagnostics/record.blood](../dev/diagnostics/record.blood) | [AG-DIAG-002 sampling, tick, monotonic expiry and exact byte limits](../dev/diagnostics/dispatch_tests.blood) | Sampling and size limits exist. Retain the instrumentation and perturbation labels when exporting a bounded capture. |

## CAP-SUPPORT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SUPPORT-001 | recorded | [engine/support/records.blood](../engine/support/records.blood) | [test_kill_during_terminal_write](../tests/support/check.py) | The process case covers interruption during a write. **Manual QA** covers disk exhaustion and physical power loss. |
| SUPPORT-002 | recorded | [engine/support/report.blood](../engine/support/report.blood) | [test_review_save_restart_and_revocation](../tests/support/check.py) | Preserve the reviewed byte sequence when copying in the editor. **Manual QA** covers the system clipboard and cancellation during interaction. |

## CAP-JOBS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-JOB-001 | recorded | [engine/jobs/dispatch.blood](../engine/jobs/dispatch.blood) | [test_external_journal_wins_over_late_cancel](../tests/jobs/check.py) | Keep terminal state consistent when a client cancels after publication. Surface the authoritative result to every connected monitor. |
| AG-JOB-002 | recorded | [engine/jobs/retained.blood](../engine/jobs/retained.blood) | [test_edit_survives_failed_preview_and_original_capture_is_stale](../tests/jobs/check.py) | Show a failed derived job separately from the committed edit. Keep stale and expired artifact errors distinguishable in the editor. |

## CAP-AGENT-UX

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-UX-001, AG-UX-002, AG-UX-005 | pending | [engine/cli/main.blood](../engine/cli/main.blood) | [stdin accepts a replay larger than an argv entry and rejects malformed or oversized input](../engine/cli/main_tests.blood) | **Research.** The [agent workflow tool](../tools/agent-bench/README.md) records calls, timing and input and output units. Token accounting and independent baseline limits remain open. |
| AG-UX-003 | recorded | [engine/cli/response.blood](../engine/cli/response.blood) | [AG-EDIT-005 stale errors retain backend diagnostics and changed paths](../engine/cli/response_tests.blood) | The [CLI smoke case](../tests/agent-bench/smoke.py) checks the stale-edit recovery hint. **Research** covers scoring other failures against authorization and diagnosis criteria. |
| AG-UX-004 | pending | [engine/playback/commands.blood](../engine/playback/commands.blood) | [game.run, game.resume and game.replay round-trip the backend JSON envelopes](../engine/playback/commands_tests.blood) | The [agent workflow tool](../tools/agent-bench/bench.py) runs both game fixtures and retains replay artifacts. **Research** covers comparable workflow results with pinned builds and evidence. |

## CAP-GUI-CMD

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-CMD-001 | recorded | [editor/search.blood](../editor/search.blood) | [GUI-CMD-001 filtered catalog drives every result and local aliases, selection does not run tools](../editor/client_tests.blood) | Search the complete versioned fixture catalog through keyboard and pointer with restricted commands. |
| GUI-CMD-002 | recorded | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Compare stale world observations and explicit resubmission with an independent CLI observer. |
| GUI-CMD-003 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-CMD-003 revoking a registered tool retains pinned geometry and clears stale action forms](../editor/client_tests.blood) | Unload a real plugin and check the stale panel, reason and recovery action without changing pinned geometry. |

## CAP-GUI-UX

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-UX-001 | pending | [editor/canvas.blood](../editor/canvas.blood) | [Native memory frontend routes a welcome pointer without starting an engine](../editor/main_tests.blood) | The launcher prefills the session. **Manual QA** covers first-time connection, visible identity and unavailable-service recovery. Interaction thresholds remain a research question. |
| GUI-UX-002 | recorded | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | The real second writer leaves a stale draft for explicit review. **Manual QA** covers visible and hidden edits, follow controls and focus after reversal. |
| GUI-UX-003 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-EVENT-006 lost acknowledgement is reconciled with the stored receipt, never resubmitted](../editor/client_tests.blood) | Receipt recovery avoids a second write. Keep actionable stale, expired and denied results visible. **Manual QA** covers recovery usability. |
| GUI-UX-004 | recorded | [editor/search.blood](../editor/search.blood) | [Search by keyboard and pointer reuses Activity, filters commits, preserves zoom and visible draft](../editor/main_tests.blood) | The memory frontend exercises alias search and keyboard access. **Research** covers keystroke and latency targets. |
| GUI-UX-005, GUI-UX-006 | pending | [editor/canvas.blood](../editor/canvas.blood) | [Search by keyboard and pointer reuses Activity, filters commits, preserves zoom and visible draft](../editor/main_tests.blood) | **Manual QA.** Follow a keyboard-only edit with a screen reader. Check semantic focus, required status signals and reduced motion on the intended platform. |
| GUI-UX-007 | pending | [editor/canvas.blood](../editor/canvas.blood) | [Native memory frontend routes a welcome pointer without starting an engine](../editor/main_tests.blood) | Compare preview and copied text, exclude secrets and keep copying free of engine side effects. **Manual QA** covers system clipboard behavior. |
| GUI-UX-008 | pending | [editor/graphics.blood](../editor/graphics.blood) | [A graphics preview binds exact frame bytes and scene revision](../editor/viewport_tests.blood) | **Manual QA.** Compare transactions, artifact freshness and private graphics settings across available layouts. Keep any unavailable layout explicit. |

## CAP-GUI-LAYOUT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-LAYOUT-001, GUI-LAYOUT-002 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Exercise invalid hierarchy and split constraints and recover the latest complete local change after an interrupted save. |
| GUI-LAYOUT-003 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Check independent selection, focus, cursor and filter state across duplicated views of the same target. |
| GUI-LAYOUT-004 | recorded | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Expire a subscription while a real window reconnects and verify a fresh authorized snapshot before declaring convergence. |
| GUI-LAYOUT-005 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Compare semantic focus after tab change, panel closure and permission loss through the native accessibility bridge. |
| GUI-LAYOUT-006 | pending | [editor/panels.blood](../editor/panels.blood) | [Only pinned views are restored. Zoom and draft state never enter the profile.](../editor/layout_tests.blood) | **Beta.** Keep transient controls tied to their owner and focus. Drag previews must remain inert until explicit confirmation. |
| GUI-LAYOUT-007, GUI-LAYOUT-009 | recorded | [editor/profile.blood](../editor/profile.blood) | [Profile fallback retains unrecognized kinds and isolates principals](../editor/layout_tests.blood) | Restart two principals on disk, migrate old layouts and retain repair reports for missing panels and sanitized imports. |
| GUI-LAYOUT-008 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | **Manual QA.** Remove a monitor during a scale change and check focus and bounds recovery when starting without that display. |
| GUI-LAYOUT-010 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-CMD-003 revoking a registered tool retains pinned geometry and clears stale action forms](../editor/client_tests.blood) | Check presets against missing field permissions and blocked actions without a capability or revision change. |
| GUI-LAYOUT-011 | pending | [editor/profile.blood](../editor/profile.blood) | [Profile fallback retains unrecognized kinds and isolates principals](../editor/layout_tests.blood) | **Beta.** Provide a sanitized layout diagnostic with repair status, focus and cursor health. Exclude grants and personal content. |
| GUI-LAYOUT-012 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-LAYOUT-012 access loss purges protected history, drafts, selections, and personal workspace](../editor/client_tests.blood) | Reconnect as a different principal and check queued deliveries and private subscriptions before the first frame. |
| GUI-LAYOUT-013 | pending | [editor/editor.blood](../editor/editor.blood) | [Read disconnects do not create writes, and an unknown receipt remains inspectable](../editor/client_tests.blood) | Window closure leaves the service running. **Manual QA** covers closing the last window with an unresolved write and confirming explicit session shutdown. |
| GUI-LAYOUT-014 | recorded | [editor/layout.blood](../editor/layout.blood) | [GUI-LAYOUT-014 two windows zoom independently and never write to saved layout or service](../editor/zoom_tests.blood) | Exercise both invocation paths on real windows during an offscreen edit. Compare focus and saved geometry. |

## CAP-GUI-EVENT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-EVENT-001, GUI-EVENT-002, GUI-EVENT-004 | recorded | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Repeat ordering, envelope and duplicate-mismatch cases on observation and lifecycle streams as well as project transactions. |
| GUI-EVENT-003 | recorded | [editor/streams.blood](../editor/streams.blood) | [World events have independent barriers, exact duplicates and atomic gap rejection](../editor/monitor_tests.blood) | The world monitor rejects gaps and stale snapshots. **Beta.** Replace project, world and job watermarks together on recovery before claiming a live view. |
| GUI-EVENT-007 | pending | [editor/streams.blood](../editor/streams.blood) | [World events have independent barriers, exact duplicates and atomic gap rejection](../editor/monitor_tests.blood) | **Beta.** Restore per-stream cursors on reconnect and recover an expired stream before showing live state. Jobs currently use polling. |
| GUI-EVENT-005 | pending | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | **Beta.** Bound transient preview updates while preserving exact edits, retained observations and terminal job outcomes. |
| GUI-EVENT-006 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-EVENT-006 lost acknowledgement is reconciled with the stored receipt, never resubmitted](../editor/client_tests.blood) | Race remote edits, dropped replies and retries across actual processes and preserve one attributed outcome. |
| GUI-EVENT-008 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-LAYOUT-012 access loss purges protected history, drafts, selections, and personal workspace](../editor/client_tests.blood) | Inject delayed old-epoch events after revocation and verify no stale delta or secret reappears. |
| GUI-EVENT-009 | pending | [editor/editor.blood](../editor/editor.blood) | [Search by keyboard and pointer reuses Activity, filters commits, preserves zoom and visible draft](../editor/main_tests.blood) | **Beta.** Preserve explicit user focus when an old contextual activation points to a deleted or replaced object. |
| GUI-EVENT-010 | recorded | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Run the full fixed-clock burst with concurrent previews and jobs. Measure reveal bounds, focus and motion options. |
| GUI-EVENT-011 | recorded | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Compare Activity with source events at retention limits, including denials, conflicts and resync markers. |
| GUI-EVENT-012 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Viewport frame binds revision, view and camera. Feedback never changes hit testing or capture.](../editor/viewport_tests.blood) | Keep pose handoff, rewind and presentation resets independent of simulation effects. **Manual QA** covers physical device loss. |
| GUI-EVENT-013 | recorded | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Attempt direct panel mutation and verify every write passes catalog validation and idempotency checks. |
| GUI-EVENT-014 | pending | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Compare editor and headless outcomes across the same project, world and job history. The current monitor polls jobs and cannot establish stream parity. |

## CAP-CODE-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-CODE-001 | recorded | [cmd/launcher/project.blood](../cmd/launcher/project.blood) | [test_create_edit_reopen](../tests/launcher/check.py) | The launcher creates and reopens a starter project with fresh grants and code trust disabled on reopen. Keep external source changes visible before reconciliation. |
| E2E-CODE-002 | recorded | [engine/gamecode/project.blood](../engine/gamecode/project.blood) | [test_build_reconcile_and_restart](../tests/gamecode/check.py) | **Beta.** The CLI can reconcile, build and restart trusted code. Make the active build and its diagnostics available when playing the edited scene. |
| E2E-CODE-003 | pending | [engine/gamecode/project.blood](../engine/gamecode/project.blood) | [pinned Blood build, restart, diagnostics and last good executable](../engine/gamecode/project_tests.blood) | **Conditional.** Restart is available. State-preserving hot reload needs an eligible profile and safe recovery of the last active build. |
| E2E-CODE-004 | recorded | [engine/gamecode/compiler.blood](../engine/gamecode/compiler.blood) | [pinned Blood build, restart, diagnostics and last good executable](../engine/gamecode/project_tests.blood) | **Beta.** Breakpoint binding alone leaves authorized live pause, stepping, stack and locals unresolved. Explain missing, stale and optimized symbols to the developer. |
| E2E-CODE-005 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [E2E-CODE-005 development package runs with separate symbols and denies untrusted workspace access](../engine/delivery/export_tests.blood) | Reproduce both profiles from one immutable tuple and audit release exclusions, symbol retrieval and last-good recovery. |

## CAP-ASSET-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-ASSET-001 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Run generated and hand-authored inputs from clean import through duplicate exports and source-free game launch. |
| E2E-ASSET-002 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [test_release_update_and_rollback](../tests/export/check.py) | Project edits invalidate current-only publication. Keep pending exports bound to their original content when an asset is reimported during packaging. |

## CAP-RUN-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-RUN-001 | recorded | [engine/playback/input.blood](../engine/playback/input.blood) | [E2E-RUN-001 half-open controls, tied sequence, focus cancellation and paused single step](../engine/playback/input_tests.blood) | Compare tick assignment through gameplay, physics and replay under time scaling, late input and native failure. |
| E2E-RUN-002 | recorded | [engine/animation/handoff.blood](../engine/animation/handoff.blood) | [SVC-ANIM-002 60 Hz kinematic target then simulated pose in both dimensions](../engine/animation/handoff_tests.blood) | Trace the corrected pose through game authority, published interpolation endpoints and the rendered frame. |
| E2E-RUN-003 | recorded | [engine/net/replica.blood](../engine/net/replica.blood) | [SVC-NET-002 E2E-RUN-003 dropped input corrects prediction and defers audio until confirmation](../engine/net/replica_tests.blood) | Observe external effect boundaries on separate peers during duplicate deliveries and reordering around rollback. |
| E2E-RUN-004 | recorded | [engine/playback/simulation.blood](../engine/playback/simulation.blood) | [E2E-RUN-004 focus change and offline intent preserve one causal shot](../engine/playback/game_tests.blood) | Compare event IDs across agent reads, UI and the actual mixer. Repeat through device loss. |
| E2E-RUN-005 | recorded | [engine/audio/binding.blood](../engine/audio/binding.blood) | [offline fixture E2E-RUN-007 old voice pins A while revised level plays B, other level keeps A](../engine/audio/binding_tests.blood) | Exercise concurrent generation leases for all active consumers, including rendering, and reject unleased access. |
| E2E-RUN-006 | recorded | [editor/monitor.blood](../editor/monitor.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional monitor scenario pairs a CLI step with the live editor. **Beta.** Recover the same replay and authorized event history after reconnect or revocation. |

## CAP-FRONTEND

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-UI-001 | recorded | [editor/client.blood](../editor/client.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional editor scenario connects to the local service and renders offscreen. Preserve project identity and refreshed catalog permissions after reopening a trusted source project. |
| E2E-UI-002 | pending | [engine/ipc/grants.blood](../engine/ipc/grants.blood) | [reject forged, stale and revoked capabilities even with matching peer UID](../engine/ipc/transport_tests.blood) | **Conditional.** The local protected transport covers local grants only. Remote profiles require authentication, revocation and recovery from lost replies. |
| E2E-UI-003 | recorded | [editor/monitor.blood](../editor/monitor.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional capture scenario compares editor and CLI artifact digests. The monitor scenario checks stale output. Keep the original camera and revision visible during a concurrent edit. |
| E2E-UI-004 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | Track independent surface lifetimes across replacement. **Manual QA** covers physical displays, projector changes and monitor loss. |

## CAP-PRODUCT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-PROD-001 | recorded | [engine/delivery/install.blood](../engine/delivery/install.blood) | [test_release_update_and_rollback](../tests/export/check.py) | The local installer case exercises launch, failed update and rollback. Confirm the player’s saved progress survives the intended migration. **Manual QA** covers the release device matrix. |

## CAP-SOUND

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SOUND-001 | recorded | [engine/audio/authoring.blood](../engine/audio/authoring.blood) | [test_stems_rights_cancellation_and_package_link](../tests/audio/check.py) | The CLI edits multiple layers, rejects a missing take and links the cooked cue. Keep the previous playable revision visible when a new cook fails. |
| SOUND-002 | recorded | [engine/audio/authoring.blood](../engine/audio/authoring.blood) | [SOUND-002 adoption requires the original writer, digest and source across a restart](../engine/audio/authoring_tests.blood) | Keep candidate review bound to the original source and writer. **Conditional.** External generation requires explicit permission, attribution and a private offline path. |
| SOUND-003 | recorded | [engine/audio/mixer.blood](../engine/audio/mixer.blood) | [offline fixture SOUND-001/003 door timing and gain cross block boundaries, stale captures fail](../engine/audio/mixer_tests.blood) | Compare the dry cue with gameplay intent and verify start, stop and lease release on a real audio device. |
| SOUND-004 | recorded | [engine/audio/routes.blood](../engine/audio/routes.blood) | [test_surface_sequences_have_isolated_history](../tests/audio/check.py) | Match the chosen surface and variation in the editor audition with the live contact event. Reject stale bindings when changing levels. |
| SOUND-005 | recorded | [engine/audio/link.blood](../engine/audio/link.blood) | [SOUND-005 invalid scene after cue stage, stale handoff and duplicate edits are atomic](../engine/audio/authoring_tests.blood) | Keep the original draft after a failed link. **Beta.** Prevent a delayed render from replacing a newer audible edit. |
| SOUND-006 | recorded | [engine/audio/link.blood](../engine/audio/link.blood) | [SOUND-006 cold published scene roots play exactly the linked cues with only reachable obligations](../engine/audio/authoring_tests.blood) | Confirm the packaged game loads the same linked cues and attribution with no unused takes or source dependency. |

## CAP-POINT-TELL

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-EDIT-006 | recorded | [engine/point/dispatch.blood](../engine/point/dispatch.blood) | [test_replay_same_tick](../tests/point/check.py) | Same-tick replay occurrences have separate targets. Keep corrected bindings visible to the recipient and refuse use after grant revocation. |
| GUI-UX-009 | recorded | [editor/recording.blood](../editor/recording.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional creator scenario selects and corrects a replay moment with typed input. **Beta.** Add opt-in speech with explicit microphone permission and a private typed fallback. |

## CAP-PLAYABLE-PREVIEW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| VER-RUN-004 | recorded | [engine/preview/dispatch.blood](../engine/preview/dispatch.blood) | [test_private_doorway_and_crash_before_accept](../tests/preview/check.py) | The private doorway leaves live state intact before acceptance. Continue to isolate saves, audio and outbound effects when extending previews to authored scenes. |
| SES-PREVIEW-024 | recorded | [engine/preview/dispatch.blood](../engine/preview/dispatch.blood) | [test_crash_after_accept_with_lost_client_reply_then_undo](../tests/preview/check.py) | A lost acceptance reply can be reconciled and undone. Keep the editor receipt and Activity entry tied to the single accepted edit. |
| GUI-UX-010 | recorded | [editor/actions.blood](../editor/actions.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | The optional creator scenario covers refusal, discard and acceptance. **Manual QA** covers focus, selection, layout and unfinished drafts when returning from a trial. |

## CAP-MUSIC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-ASSET-003 | recorded | [engine/audio/authoring.blood](../engine/audio/authoring.blood) | [test_music_edit_and_per_level_adoption](../tests/audio/check.py) | A CLI edit revises the ending and preserves the other level. Expose the saved, cooked and adopted revisions in the editor. |
| E2E-RUN-007 | recorded | [engine/audio/routes.blood](../engine/audio/routes.blood) | [test_music_edit_and_per_level_adoption](../tests/audio/check.py) | The CLI auditions revisions and changes one level binding. **Beta.** Play the chosen revision in the running game and preserve active voices on their original leases. |
| GUI-UX-011 | pending | [editor/panels.blood](../editor/panels.blood) | [test_music_edit_and_per_level_adoption](../tests/audio/check.py) | **Beta.** Add a phrase editor with audition, reopen and ending changes. Compare saved and active revisions with the CLI. **Manual QA** covers listening on the selected device. |
