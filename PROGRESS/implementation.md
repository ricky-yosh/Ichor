# Implementation references by contract

The [matrix](matrix.md) links each acceptance ID to a group below. This is
an index of source and test declarations at the integration baseline
`3cff76610045d6bc8b08ed6917d22013af3f719f`. The links open checkout paths.
See the [work log](work.md) for integration results and [evidence rules](evidence.md)
for the prerequisites of a verified claim.

- **recorded** means the named test exercises at least part of the listed behavior.
- **pending** means the links point to related code and a nearby test. A direct
  check of the listed behavior is still missing from this record.

The last column highlights open work. Additional gaps may remain.
Verify the full owner assertion in the matrix before claiming coverage.
No row records a passing run, approved fixture or qualified target.

Run `python3 PROGRESS/tools/implementation.py` to check references. For a Blood
case, use the linked test file and exact case name with the pinned toolchain
and the workspace for that package. Process checks also need the binaries
and host resources specified in the linked test.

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
| EXE-BACKEND-002 | pending | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-HANDLE-001 stale, cross-world and retired handles](../engine/physics/world_tests.blood) | Extend the single reference adapter case to one shared units, handle, timing and event fixture for every adapter. |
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
| SES-ATOMIC-019 | recorded | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [scene pilot prepared batch is discardable and recovered exactly once](../engine/scene/transaction_tests.blood) | Witness precommit rollback in a development process and crash at each persistence boundary with a clean control. |
| SES-CATALOG-013 | recorded | [engine/catalog/registry.blood](../engine/catalog/registry.blood) | [SES-CATALOG-013 every definition has a unique target, valid examples and a closed schema](../engine/catalog/protocol_tests.blood) | Compare generated OpenRPC, CLI help and client types. Reject an incompatible schema change in CI. |
| SES-CHECKPOINT-014 | recorded | [engine/live/transactions.blood](../engine/live/transactions.blood) | [SES-CHECKPOINT-014 incompatible source pins and fabricated observations cannot restore](../engine/live/world_tests.blood) | Compare the post-restore revision and event through both clients and reject an observation as a checkpoint. |
| SES-CONFLICT-005 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Repeat the two-client race with restricted changed paths and a lost reply. |
| SES-CONVERGE-012 | recorded | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Compare live editor and CLI after reconnect, redaction and a paused door edit before Step. |
| SES-CURSOR-021, SES-EVENT-004 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Stall preview delivery during edit, Undo and Redo. Compare both clients and retained audit IDs. |
| SES-DEBUG-011 | recorded | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-011 ordinary control denial and named override](../dev/live/control_tests.blood) | Pair the traced override with the identical raw request on a packaged release. Confirm refusal without any immediate or later effect. |
| SES-DEBUG-015 | recorded | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-015 pause queue ordinary edit and Step survive reply loss](../dev/live/control_tests.blood) | Witness native tick failure and verify the paused door and consumed input with a real observer. |
| SES-DISC-001 | recorded | [engine/catalog/discover.blood](../engine/catalog/discover.blood) | [SES-DISC-001 source gating and delegated task binding constrain raw access and discovery](../engine/catalog/protocol_tests.blood) | Compare ordinary and privileged catalogs and inspect actual shipping registrations. |
| SES-OBS-017 | recorded | [engine/live/transactions.blood](../engine/live/transactions.blood) | [SES-OBS-017 stale observation after Step at the same revision](../dev/live/control_tests.blood) | Submit stale and fresh world edits through the ordinary CLI at the same revision. |
| SES-PREVIEW-020 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Reproduce a preview-to-export race in two clients and compare historical labels with current-only refusal. |
| SES-PREVIEW-023 | recorded | [engine/presets/preferences.blood](../engine/presets/preferences.blood) | [test_workspace_restart_and_one_off](../tests/presets/check.py) | Repeat the CLI case with the editor. Compare cancellation, refusal and unchanged project and export inputs. |
| SES-READ-003 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [scene reads expose a coherent cursor and object versions with ordered project changes](../engine/scene/transaction_tests.blood) | Compare snapshot and field revisions under concurrent writes through RPC. |
| SES-REDACT-022 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Compare every channel with and without a hidden occurrence, including revocation and resnapshot. |
| SES-REDO-010 | recorded | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene undo and redo preserve unrelated fields and append attributed events](../engine/scene/undo_tests.blood) | Race retries, revoked authority and a fresh edit across two clients. Check event counts and history. |
| SES-RESUME-007 | recorded | [engine/scene/read.blood](../engine/scene/read.blood) | [scene retry survives retention expiry and a restored authority without reexecuting](../engine/scene/retention_tests.blood) | Reconnect from a valid watermark and require a fresh snapshot before resubscribing after expiry. |
| SES-RETRY-006 | recorded | [engine/scene/transaction.blood](../engine/scene/transaction.blood) | [test_lost_reply_crash_and_writer_resume](../tests/ipc/check.py) | Repeat after cursor expiry, principal revocation and volatile session replacement. |
| SES-SCOPE-008 | recorded | [engine/live/world.blood](../engine/live/world.blood) | [SES-SCOPE-008 live edits isolate saved scenes, handles, revision and products](../engine/live/world_tests.blood) | Reload the authored scene in a fresh world and exercise explicit promotion as a separate operation. |
| SES-TYPE-002 | recorded | [engine/rpc.blood](../engine/rpc.blood) | [command boundaries keep exact IDs and reject ambiguous parameters](../engine/rpc_tests.blood) | Exercise unknown paths, invalid field types and no-change observations across all public operations. |
| SES-UNDO-009 | recorded | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene reversal of another writer is explicit, authorized, exclusive and rechecked on redo](../engine/scene/undo_tests.blood) | Race two authorized reversals and compare histories for the owner, the agent and a read-only observer. |
| SES-UNDO-REF-018 | recorded | [engine/scene/undo.blood](../engine/scene/undo.blood) | [scene reversal conflicts on ABA writes, generation changes and incoming references](../engine/scene/undo_tests.blood) | Repeat deletion and recreation with changed outgoing references after a restart. |
| SES-VERIFY-016 | pending | [engine/catalog/game.blood](../engine/catalog/game.blood) | [SES-CATALOG-013 every definition has a unique target, valid examples and a closed schema](../engine/catalog/protocol_tests.blood) | Publish and query a verification catalog binding contract IDs, artifact schemas and pinned revisions. |

## CAP-CONTENT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| CONTENT-001, CONTENT-003, CONTENT-004 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Route texture import, move and duplicate through two clients. Verify the persisted scene still selects the original ID. |
| CONTENT-002, CONTENT-008 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-002 CONTENT-008 CONTENT-019 dependency keys and cache invalidation follow implementation and settings](../engine/content/catalog_tests.blood) | Repeat settings and source changes on a cold cache and compare untouched product hashes. |
| CONTENT-005, CONTENT-023 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-005 CONTENT-019 CONTENT-020 CONTENT-023 scan failures preserve historical products only](../engine/content/catalog_tests.blood) | Run the failing scan across a real importer boundary and reject current export of the last good generation. |
| CONTENT-006 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-006 normalized outputs are independent of candidate attempts and cache policy](../engine/content/catalog_tests.blood) | Repeat in two clean processes with pinned codecs, locale and file enumeration. Compare diagnostics and fingerprints. |
| CONTENT-007, CONTENT-022 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Compare two on-disk manifests after removing an input, then cold-load on a host without source, display or audio. |
| CONTENT-009, CONTENT-017 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-009 CONTENT-017 CONTENT-020 finite publication conformance and old-reader mutation gate](../engine/content/publication_tests.blood) | Queue a real command across replacement and verify its generation and the catalog event at the world barrier. |
| CONTENT-010, CONTENT-018 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-009 CONTENT-010 CONTENT-017 CONTENT-018 explicit adoption keeps old handles and commands pinned](../engine/content/catalog_tests.blood) | Check each reload policy and handle refresh through the active game and resource cache. |
| CONTENT-011, CONTENT-012 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-011 CONTENT-012 schema migration preserves optional data and resolves cyclic objects](../engine/content/source_tests.blood) | Retain repeated migrations, duplicate-ID rejection, forward references and unknown required field errors for each supported schema. |
| CONTENT-013 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-013 CONTENT-016 CONTENT-021 E2E-ASSET-002 generated candidate refusal, publication race and revocation](../engine/content/catalog_tests.blood) | Repeat case and Unicode alias checks on each actual target filesystem. |
| CONTENT-014 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-014 dropped events converge by hashing regular files at startup](../engine/content/operations_tests.blood) | Restart the file watcher after dropped events and compare with an uninterrupted run. |
| CONTENT-015 | recorded | [engine/content/source.blood](../engine/content/source.blood) | [CONTENT-011 CONTENT-015 migration errors are typed and leave the document intact](../engine/content/operations_tests.blood) | Exercise missing owners, broken upgrade chains and incompatible versions with an active world still pinned. |
| CONTENT-016, CONTENT-021 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-016 CONTENT-021 incomplete or corrupt staged products cannot replace the last good manifest](../engine/content/catalog_tests.blood) | Kill and time out a real importer during migration and check cleanup, original bytes and catalog visibility after restart. |
| CONTENT-019 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-019 pin importer implementation independently of its semantic version](../engine/content/catalog_tests.blood) | Retain cache and dependency traces across an implementation-only change, including a cyclic product graph. |
| CONTENT-020 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-020 sampled longer publication histories](../engine/content/publication_tests.blood) | Exercise concurrent readers through a failed publication and restart. Retain old lease outcomes and the replacement manifest. |

## CAP-RENDER

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| RENDER-AA-001 | recorded | [engine/render/history.blood](../engine/render/history.blood) | [RENDER-AA-001 camera and surface reprojection, explicit invalidations and history isolation](../engine/render/history_tests.blood) | Exercise every reset reason on a moving camera and record jitter, depth and motion across multiple views. |
| RENDER-AA-002 | recorded | [engine/render/settings.blood](../engine/render/settings.blood) | [RENDER-AA-002 explicit native fallback and strict Final refusal](../engine/render/history_tests.blood) | Repeat a capability loss on target. Verify that the client exposes the fallback or refuses Final without presenting a frame. |
| RENDER-CAPTURE-001 | recorded | [engine/render/capture.blood](../engine/render/capture.blood) | [RENDER-CAPTURE-001 fixed inputs reproduce, tolerance bounds changed pixels](../engine/render/capture_tests.blood) | Pin consecutive frames, products and settings in a retained target capture with a comparison rule. |
| RENDER-COORD-001 | recorded | [engine/render/scene.blood](../engine/render/scene.blood) | [RENDER-COORD-001 supersampling resolves geometry before pixel sprites and UI](../engine/render/history_tests.blood) | Compare exported coordinates, color, depth and pipeline metadata against the displayed target frame. |
| RENDER-GRAPH-001 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-GRAPH-001 invalid access, missing and duplicate production fail before submission](../engine/render/graph_tests.blood) | Swap a pass in a running scene, reject an incompatible same-format replacement and verify no GPU submission. |
| RENDER-GRAPH-002 | recorded | [engine/render/graph.blood](../engine/render/graph.blood) | [RENDER-GRAPH-002 off-camera caster survives independent shadow and post replacements](../engine/render/graph_tests.blood) | Trace transient allocations, queue transfers, fences and pass timings during live replacement. |
| RENDER-HEADLESS-001 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-HEADLESS-001 no graph, validation, offscreen and host-presented frames](../engine/render/renderer_tests.blood) | Run display-free and native window modes on their respective hosts and inspect actual resource creation. |
| RENDER-LIFETIME-001 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-LIFETIME-001 loss and quiescence cancel fences, retain scene and invalidate history](../engine/render/renderer_tests.blood) | Induce physical device loss during submission and verify old handles, teardown and recovery. |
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
| PHYS-TRANSFORM-001 | recorded | [engine/physics/step.blood](../engine/physics/step.blood) | [PHYS-TRANSFORM-001 paused door](../engine/physics/world_tests.blood) | Join the authored pose, prior physics query and rendered door in one pause, failure and Step trace. |

## CAP-INPUT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-INPUT-001 | recorded | [engine/input/frame.blood](../engine/input/frame.blood) | [SVC-INPUT-001 loss neutralizes only its device once and held returns require neutral](../engine/input/frame_tests.blood) | Drive a hardware disconnect while a modal owns the press, then replay assigned frames with the same game actions. |

## CAP-ANIM

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-ANIM-001 | recorded | [engine/animation/player.blood](../engine/animation/player.blood) | [SVC-ANIM-001 fixed samples and dominant clip boundary](../engine/animation/player_tests.blood) | Compare the pinned boundary pose and events through a real asset reload in two running instances. |
| SVC-ANIM-002 | recorded | [engine/animation/handoff.blood](../engine/animation/handoff.blood) | [SVC-ANIM-002 60 Hz kinematic target then simulated pose in both dimensions](../engine/animation/handoff_tests.blood) | Carry the handoff through a rendered rewind. Check history reset and external effect suppression. |

## CAP-AUDIO

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SVC-AUDIO-001 | recorded | [engine/audio/output.blood](../engine/audio/output.blood) | [bounded output loss preserves phase and shutdown fences a held callback](../engine/audio/output_tests.blood) | Induce physical device loss and reconnect under queue pressure and retain callback timing and teardown observations. |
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
| VER-ART-002 | recorded | [engine/jobs/run.blood](../engine/jobs/run.blood) | [verify component digests and attachment roles even with a new outer hash](../engine/jobs/run_tests.blood) | Rebuild the exact run from retained inputs in another process. Delete a required input and require incomplete evidence. |
| VER-OBS-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-OBS-001 seeded room, unit movement, event order and offscreen object identity](../engine/playback/contract_tests.blood) | Pin numeric comparison and check both event membership and order against an independent trace for each game. |
| VER-OBS-002 | pending | [engine/live/snapshot.blood](../engine/live/snapshot.blood) | [SES-RETRY-006 expired world receipts and invalid cursors never execute](../engine/live/world_tests.blood) | Show observation-cursor expiration and authorized resnapshot separately from the transaction stream. |
| VER-REPLAY-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-001 VER-OBS-001 report first divergence even if the last state matches](../engine/playback/replay_tests.blood) | Retain the original recording, per-tick differences and error classification for the complete replay corpus. |
| VER-REPLAY-002 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-002 pinned checkpoint at zero, early, middle and late ticks](../engine/playback/replay_tests.blood) | Repeat each declared checkpoint class with compatible, altered and missing inputs through the actual runner. |
| VER-REPLAY-003 | recorded | [dev/live/control.blood](../dev/live/control.blood) | [SES-DEBUG-015 failure after input staging is bound and leaves no effects](../dev/live/control_tests.blood) | Join the intervention, reversal and failed Step traces with release rejection using the same raw request. |
| VER-REPLAY-004 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-004 VER-REPLAY-005 reject mismatched target, content, schedule, RNG and missing streams](../engine/playback/replay_tests.blood) | Compare builds on a second target and retain the declared bitwise, tolerance or unsupported outcome. |
| VER-REPLAY-005 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-REPLAY-004 VER-REPLAY-005 reject mismatched target, content, schedule, RNG and missing streams](../engine/playback/replay_tests.blood) | Drop individual external streams and stored product generations during replay and require refusal before live substitution. |
| VER-RUN-001 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-RUN-001 E2E-RUN-002 ramp, pillar occlusion and target damage on the assigned shots](../engine/playback/game_tests.blood) | Run the two reference games headlessly from pinned project inputs and retain the process results. |
| VER-RUN-002 | pending | [engine/playback/input.blood](../engine/playback/input.blood) | [E2E-RUN-001 half-open controls, tied sequence, focus cancellation and paused single step](../engine/playback/input_tests.blood) | Exercise isolated queue and Step via the regular CLI without Debug, including retried calls and failed publication. |
| VER-RUN-003 | recorded | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-RUN-003 required capability is refused before tick zero](../engine/playback/replay_tests.blood) | Compare the diagnostic and unchanged world through the packaged runner and public CLI. |
| VER-VIS-001 | recorded | [engine/playback/presentation.blood](../engine/playback/presentation.blood) | [VER-VIS-001 exact image and audio remain independent replay claims](../engine/playback/commands_tests.blood) | Retain all frame metadata and comparison policy, including requested and active presets, alongside an actual capture. |
| VER-VIS-002 | pending | [engine/render/capture.blood](../engine/render/capture.blood) | [RENDER-CAPTURE-001 fixed inputs reproduce, tolerance bounds changed pixels](../engine/render/capture_tests.blood) | Produce the first differing frame and a retained diff artifact, and require a reason when replacing the baseline. |
| VER-VIS-003 | pending | [engine/render/capture.blood](../engine/render/capture.blood) | [RENDER-CAPTURE-001 fixed inputs reproduce, tolerance bounds changed pixels](../engine/render/capture_tests.blood) | Record exact, threshold and semantic region outcomes as separate result classes. |

## CAP-PERF

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| PERF-01, PERF-02 | pending | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-OBS-001 pause, one live Step, then bounded isolated ticks with per-system trace](../engine/schedule/executor_tests.blood) | Build a benchmark report with device, build, samples and compatible baseline. Require preregistered thresholds and variance rules. |
| PERF-03 | pending | [engine/schedule/executor.blood](../engine/schedule/executor.blood) | [EXE-OBS-001 pause, one live Step, then bounded isolated ticks with per-system trace](../engine/schedule/executor_tests.blood) | Calibrate clock domains across simulation, render submission and GPU completion. Report unavailable measurements. |
| PERF-04 | pending | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-LIFETIME-001 loss and quiescence cancel fences, retain scene and invalidate history](../engine/render/renderer_tests.blood) | Measure memory and resource counts across repeated load and unload cycles against an approved cache allowance. |
| PERF-05 | pending | [engine/playback/replay.blood](../engine/playback/replay.blood) | [VER-VIS-001 exact image and audio remain independent replay claims](../engine/playback/commands_tests.blood) | Compare telemetry on and off for identical simulation results and bound capture overhead. |
| PERF-06 | pending | [engine/render/settings.blood](../engine/render/settings.blood) | [RENDER-AA-002 explicit native fallback and strict Final refusal](../engine/render/history_tests.blood) | Report quality changes in a separate benchmark lane tied to the selected fallback and baseline. |

## CAP-QUAL

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| QUAL-01 | pending | [engine/delivery/export.blood](../engine/delivery/export.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Reject a genuinely absent target capability or toolchain during export and retain the actionable report. |
| QUAL-02 | pending | [engine/schedule/backend.blood](../engine/schedule/backend.blood) | [EXE-BACKEND-001 reject missing requirements and undeclared fallbacks](../engine/schedule/backend_tests.blood) | Connect runtime negotiation to the installed package manifest and exercise device-specific fallback. |
| QUAL-03 | pending | [engine/physics/world.blood](../engine/physics/world.blood) | [PHYS-CAP-001 named rejection and opt-in fallback](../engine/physics/world_tests.blood) | Run the portable fixture against another declared adapter and separate single-adapter and extension results. |
| QUAL-04 | recorded | [engine/delivery/closure.blood](../engine/delivery/closure.blood) | [EXPORT-001-006 native package pins rights exact closure failure recovery and source-free launch](../engine/delivery/export_tests.blood) | Run the package without display or audio devices in a clean environment and retain the fixed-tick output. |
| QUAL-05 | recorded | [engine/render/renderer.blood](../engine/render/renderer.blood) | [RENDER-LIFETIME-001 loss and quiescence cancel fences, retain scene and invalidate history](../engine/render/renderer_tests.blood) | Induce real graphics and audio device loss and verify recovery on the nominated target. |
| QUAL-06 | recorded | [engine/schedule/plugins.blood](../engine/schedule/plugins.blood) | [EXE-PLUGIN-003 rollback removes only provisional registrations in reverse](../engine/schedule/plugins_tests.blood) | Verify native adapters, callbacks and service handles after failed initialization and application shutdown. |
| QUAL-07 | pending | [engine/audio/output.blood](../engine/audio/output.blood) | [bounded output loss preserves phase and shutdown fences a held callback](../engine/audio/output_tests.blood) | Suspend and resume the application across supported lifecycle transitions on real hardware. |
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
| AG-READ-001, AG-READ-003 | pending | [engine/catalog/scene.blood](../engine/catalog/scene.blood) | [scene reads expose a coherent cursor and object versions with ordered project changes](../engine/scene/transaction_tests.blood) | Implement and exercise selective paged reads with path, projection, caller and watermark binding on expiry. |
| AG-READ-002 | pending | [engine/scene/read.blood](../engine/scene/read.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Distinguish redacted, omitted and unavailable fields and verify authorized history expansion without leaking hidden metadata. |
| AG-READ-004 | pending | [engine/live/dispatch.blood](../engine/live/dispatch.blood) | [SES-READ-003 authorized live inspection and semantic queries](../engine/live/world_tests.blood) | Bind reads to the exact retained observation and reject stale epoch, incarnation, sequence, phase and safe point together. |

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
| AG-DIAG-001, AG-DIAG-002 | pending | [engine/support/report.blood](../engine/support/report.blood) | [SUPPORT-002 reviewed bytes are immutable, bounded and scoped without Debug](../engine/support/report_tests.blood) | Local reports cover a different scope. Add bounded opt-in development traces with provenance, perturbation, redaction and artifact retrieval. |

## CAP-SUPPORT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SUPPORT-001 | recorded | [engine/support/records.blood](../engine/support/records.blood) | [SUPPORT-001 clean restart, interrupted operation, torn tail and private files](../engine/support/records_tests.blood) | Kill a real writer, recover a flushed record and verify rotation and expiry during disk exhaustion. |
| SUPPORT-002 | recorded | [engine/support/report.blood](../engine/support/report.blood) | [SUPPORT-002 reviewed bytes are immutable, bounded and scoped without Debug](../engine/support/report_tests.blood) | Compare CLI, saved bytes and the real GUI clipboard. Test cancellation and revoked references while events arrive. |

## CAP-JOBS

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-JOB-001 | recorded | [engine/jobs/jobs.blood](../engine/jobs/jobs.blood) | [cancel wins before publication, cannot roll back a committed artifact](../engine/jobs/jobs_tests.blood) | Repeat both cancellation orders for import, build and capture through CLI and RPC. Compare GUI terminal outcomes. |
| AG-JOB-002 | recorded | [engine/jobs/jobs.blood](../engine/jobs/jobs.blood) | [job failure preserves transaction attribution and earlier retained output](../engine/jobs/jobs_tests.blood) | Join a successful edit with failed cook and capture jobs. Retrieve exact, expired and revoked artifacts through real clients. |

## CAP-AGENT-UX

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-UX-001, AG-UX-002, AG-UX-005 | pending | [engine/cli/main.blood](../engine/cli/main.blood) | [stdin accepts a replay larger than an argv entry and rejects malformed or oversized input](../engine/cli/main_tests.blood) | Build the named benchmark runner and retain requests, tokens, latency distributions and independent threshold comparisons. |
| AG-UX-003 | pending | [engine/cli/response.blood](../engine/cli/response.blood) | [AG-EDIT-005 stale errors retain backend diagnostics and changed paths](../engine/cli/response_tests.blood) | Score each injected failure for diagnosis and legal next steps across authorized and restricted contexts. |
| AG-UX-004 | pending | [engine/playback/commands.blood](../engine/playback/commands.blood) | [game.run, game.resume and game.replay round-trip the backend JSON envelopes](../engine/playback/commands_tests.blood) | Bind both benchmark journeys to the shared game fixtures, replay outputs and raw artifact hashes. |

## CAP-GUI-CMD

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-CMD-001 | recorded | [editor/search.blood](../editor/search.blood) | [GUI-CMD-001 filtered catalog drives every result and local aliases, selection does not run tools](../editor/client_tests.blood) | Search the complete versioned fixture catalog through keyboard and pointer with restricted commands. |
| GUI-CMD-002 | recorded | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Compare stale world observations and explicit resubmission with an independent CLI observer. |
| GUI-CMD-003 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-CMD-003 revoking a registered tool retains pinned geometry and clears stale action forms](../editor/client_tests.blood) | Unload a real plugin and check the stale panel, reason and recovery action without changing pinned geometry. |

## CAP-GUI-UX

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-UX-001 | pending | [editor/canvas.blood](../editor/canvas.blood) | [Native memory frontend routes a welcome pointer without starting an engine](../editor/main_tests.blood) | Run the fresh-profile onboarding study and retain action counts and unavailable service observations. |
| GUI-UX-002 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Viewport frame binds revision, view and camera. Feedback never changes hit testing or capture.](../editor/viewport_tests.blood) | Record repeated visible and hidden edits with follow controls, draft preservation and authorized reversals. |
| GUI-UX-003 | pending | [editor/client.blood](../editor/client.blood) | [Read disconnects do not create writes, and an unknown receipt remains inspectable](../editor/client_tests.blood) | Repeat stale, lost, unauthorized and expired artifact cases and score legal recovery without silent retries. |
| GUI-UX-004 | pending | [editor/search.blood](../editor/search.blood) | [GUI-CMD-001 filtered catalog drives every result and local aliases, selection does not run tools](../editor/client_tests.blood) | Measure preregistered alias discovery keystrokes and p95 interaction time. |
| GUI-UX-005, GUI-UX-006 | pending | [editor/canvas.blood](../editor/canvas.blood) | [Search by keyboard and pointer reuses Activity, filters commits, preserves zoom and visible draft](../editor/main_tests.blood) | Measure keyboard and screen-reader task completion. Compare semantic focus and required signals under reduced motion. |
| GUI-UX-007 | pending | [editor/canvas.blood](../editor/canvas.blood) | [Native memory frontend routes a welcome pointer without starting an engine](../editor/main_tests.blood) | Compare copied and previewed onboarding text while observing clipboard, permission boundaries and process activity. |
| GUI-UX-008 | pending | [editor/graphics.blood](../editor/graphics.blood) | [A graphics preview binds exact frame bytes and scene revision](../editor/viewport_tests.blood) | Compare transactions, jobs, artifact freshness and private graphics choices across all three editor layouts. |

## CAP-GUI-LAYOUT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-LAYOUT-001, GUI-LAYOUT-002 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Exercise invalid hierarchy and split constraints and recover the latest complete local change after an interrupted save. |
| GUI-LAYOUT-003 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Check independent selection, focus, cursor and filter state across duplicated views of the same target. |
| GUI-LAYOUT-004 | recorded | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Expire a subscription while a real window reconnects and verify a fresh authorized snapshot before declaring convergence. |
| GUI-LAYOUT-005 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Compare semantic focus after tab change, panel closure and permission loss through the native accessibility bridge. |
| GUI-LAYOUT-006 | pending | [editor/panels.blood](../editor/panels.blood) | [Only pinned views are restored. Zoom and draft state never enter the profile.](../editor/layout_tests.blood) | Exercise transient owner and focus lifetime, dismissal rules, inert drag previews and explicit pin promotion. |
| GUI-LAYOUT-007, GUI-LAYOUT-009 | recorded | [editor/profile.blood](../editor/profile.blood) | [Profile fallback retains unrecognized kinds and isolates principals](../editor/layout_tests.blood) | Restart two principals on disk, migrate old layouts and retain repair reports for missing panels and sanitized imports. |
| GUI-LAYOUT-008 | recorded | [editor/layout.blood](../editor/layout.blood) | [Independent view IDs, duplicate camera, grouping, floating, rehome and atomic rejection](../editor/layout_tests.blood) | Remove a monitor during a DPI change, then recover focus and bounds in a no-display start. |
| GUI-LAYOUT-010 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-CMD-003 revoking a registered tool retains pinned geometry and clears stale action forms](../editor/client_tests.blood) | Check presets against missing field permissions and blocked actions without a capability or revision change. |
| GUI-LAYOUT-011 | pending | [editor/profile.blood](../editor/profile.blood) | [Profile fallback retains unrecognized kinds and isolates principals](../editor/layout_tests.blood) | Emit and inspect a sanitized layout diagnostic with identity, repair, focus and cursor health. |
| GUI-LAYOUT-012 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-LAYOUT-012 access loss purges protected history, drafts, selections, and personal workspace](../editor/client_tests.blood) | Reconnect as a different principal and check queued deliveries and private subscriptions before the first frame. |
| GUI-LAYOUT-013 | pending | [editor/editor.blood](../editor/editor.blood) | [Read disconnects do not create writes, and an unknown receipt remains inspectable](../editor/client_tests.blood) | Close the actual last window during an unresolved write. Observe server ownership and explicit session closure. |
| GUI-LAYOUT-014 | recorded | [editor/layout.blood](../editor/layout.blood) | [GUI-LAYOUT-014 two windows zoom independently and never write to saved layout or service](../editor/zoom_tests.blood) | Exercise both invocation paths on real windows during an offscreen edit. Compare focus and saved geometry. |

## CAP-GUI-EVENT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| GUI-EVENT-001, GUI-EVENT-002, GUI-EVENT-004 | recorded | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Repeat ordering, envelope and duplicate-mismatch cases on observation and lifecycle streams as well as project transactions. |
| GUI-EVENT-003, GUI-EVENT-007 | pending | [editor/client.blood](../editor/client.blood) | [GUI-EVENT-006 lost acknowledgement is reconciled with the stored receipt, never resubmitted](../editor/client_tests.blood) | Reconnect with per-stream cursors and replace all watermarks atomically after one stream expires. |
| GUI-EVENT-005 | pending | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Bound transient preview summaries and reject summaries covering retained observations, edits or terminal jobs. |
| GUI-EVENT-006 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-EVENT-006 lost acknowledgement is reconciled with the stored receipt, never resubmitted](../editor/client_tests.blood) | Race remote edits, dropped replies and retries across actual processes and preserve one attributed outcome. |
| GUI-EVENT-008 | recorded | [editor/client.blood](../editor/client.blood) | [GUI-LAYOUT-012 access loss purges protected history, drafts, selections, and personal workspace](../editor/client_tests.blood) | Inject delayed old-epoch events after revocation and verify no stale delta or secret reappears. |
| GUI-EVENT-009 | pending | [editor/editor.blood](../editor/editor.blood) | [Search by keyboard and pointer reuses Activity, filters commits, preserves zoom and visible draft](../editor/main_tests.blood) | Test versioned contextual activation, deletion and recreated target generations without accidental focus. |
| GUI-EVENT-010 | recorded | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Run the full fixed-clock burst with concurrent previews and jobs. Measure reveal bounds, focus and motion options. |
| GUI-EVENT-011 | recorded | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Compare Activity with source events at retention limits, including denials, conflicts and resync markers. |
| GUI-EVENT-012 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Viewport frame binds revision, view and camera. Feedback never changes hit testing or capture.](../editor/viewport_tests.blood) | Replace presentation history during reset, rewind, device loss and pose handoff with independent effect counters. |
| GUI-EVENT-013 | recorded | [editor/actions.blood](../editor/actions.blood) | [GUI-CMD-002 reviewed draft races a real second writer and must be explicitly rebased](../editor/rpc_tests.blood) | Attempt direct panel mutation and verify every write passes catalog validation and idempotency checks. |
| GUI-EVENT-014 | pending | [editor/projection.blood](../editor/projection.blood) | [Gaps, altered duplicates, wrong scope, redactions and malformed tails block delivery atomically](../editor/projection_tests.blood) | Feed a GUI and a separate headless consumer the same multi-stream history and compare terminal diagnostics. |

## CAP-CODE-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-CODE-001 | recorded | [engine/gamecode/project.blood](../engine/gamecode/project.blood) | [source adoption requires a trusted host, exact disk hash and revision](../engine/gamecode/project_tests.blood) | Reopen a real template with two clients after a conflicting external edit and a lost acknowledgement. |
| E2E-CODE-002 | recorded | [engine/gamecode/compiler.blood](../engine/gamecode/compiler.blood) | [pinned Blood build, restart, diagnostics and last good executable](../engine/gamecode/project_tests.blood) | Race catalog activation against incompatible content and compare the active pair through both clients. |
| E2E-CODE-003 | pending | [engine/gamecode/project.blood](../engine/gamecode/project.blood) | [pinned Blood build, restart, diagnostics and last good executable](../engine/gamecode/project_tests.blood) | The current test exercises restart and unavailable reload. Qualify state transfer, rollback and retry before claiming hot reload. |
| E2E-CODE-004 | recorded | [engine/gamecode/compiler.blood](../engine/gamecode/compiler.blood) | [pinned Blood build, restart, diagnostics and last good executable](../engine/gamecode/project_tests.blood) | Symbol binding leaves live pause, stepping, locals and stale or optimized symbol cases unobserved. |
| E2E-CODE-005 | recorded | [engine/delivery/export.blood](../engine/delivery/export.blood) | [E2E-CODE-005 development package runs with separate symbols and denies untrusted workspace access](../engine/delivery/export_tests.blood) | Reproduce both profiles from one immutable tuple and audit release exclusions, symbol retrieval and last-good recovery. |

## CAP-ASSET-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-ASSET-001 | recorded | [engine/content/runtime.blood](../engine/content/runtime.blood) | [CONTENT-001 CONTENT-003 CONTENT-004 CONTENT-007 CONTENT-022 E2E-ASSET-001 rename and package typed closure](../engine/content/catalog_tests.blood) | Run generated and hand-authored inputs from clean import through duplicate exports and source-free game launch. |
| E2E-ASSET-002 | recorded | [engine/content/catalog.blood](../engine/content/catalog.blood) | [CONTENT-013 CONTENT-016 CONTENT-021 E2E-ASSET-002 generated candidate refusal, publication race and revocation](../engine/content/catalog_tests.blood) | Exercise import failure, concurrent publication and rights revocation while exporting through the actual backend. |

## CAP-RUN-FLOW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-RUN-001 | recorded | [engine/playback/input.blood](../engine/playback/input.blood) | [E2E-RUN-001 half-open controls, tied sequence, focus cancellation and paused single step](../engine/playback/input_tests.blood) | Compare tick assignment through gameplay, physics and replay under time scaling, late input and native failure. |
| E2E-RUN-002 | recorded | [engine/animation/handoff.blood](../engine/animation/handoff.blood) | [SVC-ANIM-002 60 Hz kinematic target then simulated pose in both dimensions](../engine/animation/handoff_tests.blood) | Trace the corrected pose through game authority, published interpolation endpoints and the rendered frame. |
| E2E-RUN-003 | recorded | [engine/net/replica.blood](../engine/net/replica.blood) | [SVC-NET-002 E2E-RUN-003 dropped input corrects prediction and defers audio until confirmation](../engine/net/replica_tests.blood) | Observe external effect boundaries on separate peers during duplicate deliveries and reordering around rollback. |
| E2E-RUN-004 | recorded | [engine/playback/simulation.blood](../engine/playback/simulation.blood) | [E2E-RUN-004 focus change and offline intent preserve one causal shot](../engine/playback/game_tests.blood) | Compare event IDs across agent reads, UI and the actual mixer. Repeat through device loss. |
| E2E-RUN-005 | recorded | [engine/audio/binding.blood](../engine/audio/binding.blood) | [offline fixture E2E-RUN-007 old voice pins A while revised level plays B, other level keeps A](../engine/audio/binding_tests.blood) | Exercise concurrent generation leases for all active consumers, including rendering, and reject unleased access. |
| E2E-RUN-006 | pending | [editor/projection.blood](../editor/projection.blood) | [Project cursor delivers committed changes exactly once, no visual replays, no draft writes](../editor/projection_tests.blood) | Observe one authoritative replay through editor and CLI during reconnect and revocation. Repeat paused live controls separately. |

## CAP-FRONTEND

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-UI-001 | recorded | [editor/client.blood](../editor/client.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | Run the opt-in native service exercise on a supported host. Compare the selected descriptor and reopened source catalog with CLI. |
| E2E-UI-002 | pending | [engine/ipc/grants.blood](../engine/ipc/grants.blood) | [reject forged, stale and revoked capabilities even with matching peer UID](../engine/ipc/transport_tests.blood) | Local protected transport is the nearest case. Qualify remote authentication, revoked epochs and lost-reply reconciliation separately. |
| E2E-UI-003 | recorded | [editor/viewport.blood](../editor/viewport.blood) | [Viewport frame binds revision, view and camera. Feedback never changes hit testing or capture.](../editor/viewport_tests.blood) | Race a capture job against another writer and compare historical labels, lease identity and retained bytes. |
| E2E-UI-004 | pending | [editor/viewport.blood](../editor/viewport.blood) | [Editor service worker and optional native offscreen exercise](../editor/host_tests.blood) | Detach and recreate real surfaces during submission, including monitor loss with a second active window. |

## CAP-PRODUCT

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-PROD-001 | recorded | [engine/delivery/install.blood](../engine/delivery/install.blood) | [test_release_update_and_rollback](../tests/export/check.py) | Run both representative games after a failed migration and rollback. Verify saved progress is usable once under the approved policy. |

## CAP-SOUND

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| SOUND-001 | recorded | [engine/audio/cook.blood](../engine/audio/cook.blood) | [offline fixture SOUND-001 original bytes stay intact, corrupt data and uncleared takes fail](../engine/audio/source_tests.blood) | Reopen, edit and recook the two-stem door from original bytes and verify last-good publication after a missing stem. |
| SOUND-002 | recorded | [engine/audio/provider.blood](../engine/audio/provider.blood) | [offline fixture SOUND-002 refusal precedes provider dispatch, cancellation leaves project untouched](../engine/audio/provider_tests.blood) | Observe actual outbound traffic and inspect attribution across authorized provider replacement and offline rebuilding. |
| SOUND-003 | recorded | [engine/audio/mixer.blood](../engine/audio/mixer.blood) | [offline fixture SOUND-001/003 door timing and gain cross block boundaries, stale captures fail](../engine/audio/mixer_tests.blood) | Compare the dry cue with gameplay intent and verify start, stop and lease release on a real audio device. |
| SOUND-004 | recorded | [engine/audio/mixer.blood](../engine/audio/mixer.blood) | [offline fixture SOUND-004 seeded foot contacts alternate by surface and emitter after cold load](../engine/audio/mixer_tests.blood) | Compare editor audition and game contact traces, including unknown surfaces and stale generations. |
| SOUND-005 | recorded | [engine/audio/binding.blood](../engine/audio/binding.blood) | [offline fixture SOUND-005 stale handoff fails, draft survives, fresh replacement reopens](../engine/audio/binding_tests.blood) | Race the CLI gain change with an active editor draft, expired subscription and late audio render. |
| SOUND-006 | recorded | [engine/audio/cook.blood](../engine/audio/cook.blood) | [offline fixture SOUND-006 two cold products exclude originals and unused takes, detect tampering](../engine/audio/mixer_tests.blood) | Load both bindings in the actual release package and audit rights, exclusions, unused takes and required notices. |

## CAP-POINT-TELL

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| AG-EDIT-006 | recorded | [engine/point/grant.blood](../engine/point/grant.blood) | [AG-EDIT-006 correction first invalidates old plan and list even after returning to the floor](../engine/point/point_tests.blood) | Run both correction orders across CLI and RPC, including deleted targets, same-tick events and revoked grants. |
| GUI-UX-009 | pending | [editor/actions.blood](../editor/actions.blood) | [AG-EDIT-006 verified playback distinguishes each simultaneous occurrence and rejects forged evidence](../engine/point/replay_tests.blood) | Drive scene and replay target selection in the editor with typing, speech and microphone denial. Inspect the second client. |

## CAP-PLAYABLE-PREVIEW

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| VER-RUN-004 | recorded | [engine/preview/doorway.blood](../engine/preview/doorway.blood) | [VER-RUN-004 matched inputs reach pickup only in candidate and leave project untouched](../engine/preview/dispatch_tests.blood) | Observe saves and external effects against a live control through delayed callbacks, cancellation and restart. |
| SES-PREVIEW-024 | recorded | [engine/preview/dispatch.blood](../engine/preview/dispatch.blood) | [SES-PREVIEW-024 stale base generation catalog build candidate bytes and retry key refuse without publication](../engine/preview/accept_tests.blood) | Race acceptance, discard, revocation and termination in two processes. Verify a single attributed history entry. |
| GUI-UX-010 | pending | [editor/actions.blood](../editor/actions.blood) | [SES-PREVIEW-024 accept commits reviewed edit once and recovers only its receipt](../engine/preview/dispatch_tests.blood) | Drive both trial choices in the editor with a second observer and compare focus, draft, layout and undo history. |

## CAP-MUSIC

| Contract IDs | Mapping | Code | Test declaration | Remaining work |
| --- | --- | --- | --- | --- |
| E2E-ASSET-003 | recorded | [engine/audio/source.blood](../engine/audio/source.blood) | [offline fixture E2E-ASSET-003 new ending preserves original opening on cold load](../engine/audio/source_tests.blood) | Change only the ending with the regular CLI, interrupt the cook and inspect adoption and retained rights. |
| E2E-RUN-007 | recorded | [engine/audio/binding.blood](../engine/audio/binding.blood) | [offline fixture E2E-RUN-007 old voice pins A while revised level plays B, other level keeps A](../engine/audio/binding_tests.blood) | Adopt the accepted trial through the actual game service and compare pre/post-adoption playback to fresh auditions. |
| GUI-UX-011 | pending | [editor/panels.blood](../editor/panels.blood) | [RPC save and cook survive a snapshot, audition publishes exactly retrievable WAV bytes](../engine/audio/service_tests.blood) | Compose, audition and revise in the selected authoring workflow. Verify CLI parity and actual listening during late renders. |
