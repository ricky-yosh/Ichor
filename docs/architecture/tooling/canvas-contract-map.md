# Reactive canvas acceptance and review plan

**Proposed checks.** Find the [design references and scope](../../../PROGRESS/matrix.md#design-references)
for the task. Follow [UI acceptance](../../../PROGRESS/evidence.md#ui-acceptance)
for captures and [editor tests](../../../editor/README.md#verification). See the
[character comparison](#character-comparison-fixture) and
[zoom round trip](#zoom-round-trip) for worked examples.

| Proposed checks | Canonical source | Shared oracle and new GUI observable |
| --- | --- | --- |
| GUI-CMD-001–003 | [Command bar](reactive-canvas.md#interface-acceptance) | SES-DISC/CATALOG/CONFLICT and AG-DISC; every available tool has a manual path, search opens/reviews without mutation, plugin removal produces recoverable stale view. |
| GUI-UX-001–008 | [Experience](canvas-experience.md#measurement-plan-and-proposed-contract-checks) | AG-UX and SES, with editor-specific focus and accessibility observations. Check calm first launch, copy-only onboarding, explicit draft review, presets and mode parity. |
| GUI-UX-009–011 | [Creator checks](canvas-experience.md#measurement-plan-and-proposed-contract-checks) | [Point & Tell, playable trials and music](../../../PROGRESS/creator-workflows.md) require real interaction beyond the headless checks. |
| GUI-FOUND-001 | [Editor UI foundation](frontend-integration.md#editor-ui-foundation) | Compare shared primitives across workspaces, themes and accessibility settings without changing project state. |
| TERRAIN-003, MESH-WORKSPACE-001, MESH-003, SPRITE-003, TEXTURE-003, CINEMA-003 | [Authoring journeys](../game-development-workflows.md#authoring-journeys) | Compare [each tool](authoring/README.md) with the CLI and playback. Resume both unfinished edits across [S05](authoring/mesh.md#scene-to-mesh-and-back) before accepting mesh interaction. |
| GUI-LAYOUT-001–014 | [Layout](canvas-layout.md#proposed-contract-checks) | SES projections and local layout fixtures for tree validity, independent views, persistence, focus, monitor recovery, profile isolation, diagnostics and [zoom](#zoom-round-trip). |
| GUI-EVENT-001–014 | [Events](canvas-events.md#contract-checks) | SES event/observation streams, VER and AG-JOB/DISC; ordered projection, separate cursors, stale/revoked/pending states, bounded auto-reveal, history and render feedback. |

## Fixture and metric registration

Register fixture ID/version, project/content/profile/catalog identity, capability and authorization projection, event and mutation scripts including tick/safe-point/stream identities, deterministic presentation clock for automated checks, window/work-area/DPI data, expected semantic tree/focus/geometry and backend event/revision predicates. Preserve raw event trace, GUI policy trace, snapshot hashes, and screenshot/layout artifact references. Missing target capability or baseline is incomplete/unsupported, not pass. A negative test may pass only by producing its prescribed rejection and unchanged-state oracle.

| Fixture hypothesis | Script and oracle |
| --- | --- |
| First launch / onboarding | Fresh local profile, disconnected, blank canvas with top search, connection status and copy prompts. Copy/paste fixture compares pre-shown bytes, checks no secret/hidden context and zero network/process/engine mutation. Open an existing authorized project by three explicit actions; no permanent run strip/panels. |
| Reactive burst | Connected Follow preference, 100 accepted edits, 1,000 supersedable preview observations and five job outcomes over 10 s virtual presentation time. Compare backend oracle and authorized projection; check reveal/pulse/toast budgets, no focus steal, held draft/pin geometry unchanged. |
| Human and agent conflict | Two concurrent clients and a selected object. GUI reads, types draft, CLI commits, GUI submits old revision; conflict, no effect and draft preserved. Reread and explicitly reapply; verify resulting event and caller-scoped undo with dependent reference conditions. |
| Reconnect / permission change | Duplicate, malformed duplicate, gapped transaction and observation streams, session reset, auth revocation mid-queue, cursor expiry. No hidden details or fabricated state; catch-up/resnapshot then converge. No auto-reveal burst from history. |
| Personal layout | Two profiles on same project, duplicate overview/detail cameras, dock/tab/pin and detach preview to monitor B. Toggle Follow/quiet, lose B, change DPI, close last window with pending edit, reopen. Assert local state isolation, recoverable view and focus, unchanged engine revisions (except explicit edits), no silent retry. |
| Run / artifact | Headless test + offscreen capture, job terminal then concurrent edit. Visible stale artifact labels, actual failure/unsupported status and trace reference; command bar can open results without rerun. |

Provisional experience metrics (not measured): fixed 30 supported runs per task/profile for initial study; 95% means at least 29/30, 98% means 30/30; report exact counts, input method and uncertainty. Evaluate keyboard-only, pointer, screen reader/semantic navigation, high contrast, font scaling and reduced motion separately. Define short alias and interaction timing boundaries before command-bar latency assertions. GUI frontend budgets concern presentation, not engine throughput; use [performance](../performance-design.md) for end-to-end measured engine timing.

## Character comparison fixture

Use the [shared rule](canvas-events.md#showing-an-accepted-edit) on an
isolated authored scene with one character and a second unrelated target.
Record the authorized transaction trace and GUI frame, overlay, focus and
layout traces. Run under both proposed Follow defaults with explicit on/off
controls. Start positive feedback cases with Follow enabled. Record separate
outcomes under each M6 check. Journey success rates cannot waive privacy,
input preservation or frame safety failures.

- **GUI-CMD-001 and GUI-LAYOUT-002 · Search and pin.** From Quiet Canvas,
  click the visible top search, type Agent Activity and choose the result.
  Repeat by shortcut and Enter. Require one panel ID, no dedicated button
  dependency and zero engine writes. Filter by agent and pin. Send two
  matching edits around a different actor's edit. Require two live matches,
  unchanged filter and placement, no frozen transaction. Unpin and close.
- **GUI-UX-002 · Visible edit.** Commit X from 2 to 8 by CLI and repeat by
  RPC. At the first compatible frame require an origin ghost and destination
  outline in the visible viewport, an X-only highlight in the visible
  inspector, both when both are visible, one Activity entry and no offscreen
  indicator. Require zero automatic panel or window opens.
  Clip an out-of-view origin. Hit-testing never returns the ghost.
  With draft 5 selected, preserve bytes, selection, caret and base revision,
  reject stale submit and keep committed 8 visible alongside.
- **GUI-UX-002 · Offscreen edit.** With the X inspector closed, test a closed
  scene, an out-of-view destination and another active page separately. Require a quiet command-bar cue and zero new
  panels or windows. Repeat with Activity closed, unpinned, pinned and
  filtered out. Only an already pinned, visible matching row with spare
  room may add the optional read-only delta. Test a narrow row with no spare
  room and require no delta. Across visible and offscreen cases compare
  page, geometry, scroll, focus, selection and camera before and after. Type through the commit
  in search and in a draft. Require uninterrupted composition, unchanged
  caret visibility and exactly the intended input.
- **GUI-EVENT-010 · Burst.** Send X = 4, 6, 8 from 2 at 0, 100 and 200 ms.
  Present after each reduction. Require three ordered commits, one visible
  field pulse showing 2 → 4, 2 → 6, then 2 → 8 and no gameplay changes.
  With a two-second fixture lifetime begin dismissal at 2200 ms within one
  frame. Repeat offscreen and require one updated indicator, zero reveals.
- **GUI-EVENT-010 and GUI-UX-006 · Recovery.** Reduced motion produces
  readable static feedback and zero animation. Pending, rejected, duplicate,
  simulation-only and catch-up inputs produce no new comparisons. Interrupt
  a burst with a human edit, reset or disconnect. Never bridge the boundary.
  Clear live cues on reset or disconnect. Require no backlog cues and one cue for the
  first fresh eligible commit. With Follow disabled or paused
  repeat visible and offscreen edits with Activity closed and pinned.
  Require zero automatic emphasis, updated committed state and one
  inspectable Activity entry per transaction, with unchanged personal layout.
- **E2E-UI-003 · Frame compatibility.** Delay the destination frame and
  independently change target, content generation, camera, view or surface
  lease. Require zero misplaced ghosts, stale labelling and permitted text.
  Restore a matching frame before expiry and check both projected positions.
  Repeat after expiry or a newer commit and require no old overlay. Compare
  saved scene and game capture with feedback disabled. Neither contains the
  ghost. Record reduction, first compatible frame and presentation times
  separately so renderer delay remains visible.
- **GUI-UX-002 · Existing views.** With X visible only in a personal window,
  require one local delta and no transient panel. Let the emphasis expire and check
  that the window, selection and draft remain. A human Undo cannot silently
  target the agent's move. After another client writes X require `conflict.undo`
  for the original writer and no new comparison. In a clean run select
  the agent's move. Inspection alone makes zero writes. Repeat the
  [two-client Undo and Redo cases](session-design.md#reversing-an-agent-edit)
  from M3. Both clients see 8 → 2 → 8 and one Activity entry per commit
  for an authorized reversal. A denial, stale inverse or revoked Redo
  adds no commit. Preserve personal layout, focus and any unrelated draft.
- **GUI-EVENT-010 and E2E-UI-003 · Replay.** After X reaches 10, choose
  Show in Scene twice for 2 → 8. Repeat for Show on Map. Require one
  canonical view ID, zero opens if present or one if closed, no recenter,
  historical labels and original revisions. With both poses in view require
  the retained ghost and destination marker, current X still 10 and zero
  writes, simulation steps or gameplay events. Where duplication is supported,
  repeat both starting states with a human-created duplicate open (GUI-LAYOUT-003). Its ID,
  camera and overlays must remain untouched. Change geometry or transform
  space independently, then test out-of-view poses. Require text without
  misleading ghosts. Expire detail during inspection and require unavailable
  status on both the open inspection and a new request.
- **GUI-LAYOUT-006 and GUI-EVENT-010 · Optional pop-out.** If supported,
  explicitly detach one change, then commit another. Require one read-only
  inspection still showing the chosen transaction, no new editable scene
  or durable pin. Dismiss and verify the existing scene and live Activity
  survive. Repeat with access revoked while detached. Require zero protected
  detail in the row, overlay, window, accessibility tree or replay. Restore
  layout and verify no comparison values persisted. Run revocation checks
  on the main views even when detachment is unsupported.

## Zoom round trip

Proposed M6 fixture for [GUI-LAYOUT-014](canvas-layout.md#zoom-panel--restore-layout).

1. Start with a focused Scene, a split containing two tabs and an unfinished
   Inspector draft. Record the tree, geometry, focus, camera, selection,
   saved profile digest and layout revision. Observe a second window when
   supported. Keep Mira outside both the normal and enlarged view.
2. Zoom Scene via search. With Follow on, deliver the [offscreen move](#character-comparison-fixture).
   Require one Activity entry and the cue in reserved command-bar space.
   Verify uninterrupted Scene
   focus, fixed camera, unchanged selection, no other window change and
   no panel reveal. Count the agent's transaction separately from the toggles.
3. Restore and compare the recorded state, including the intact draft and
   saved digest. Repeat via shortcut with Follow off and quiet history.
   During text composition, exercise a candidate shortcut that conflicts
   with the input method. Check for lost characters or an accidental toggle
   before accepting the binding. Test monitor loss and revocation separately
   under GUI-LAYOUT-008/012.

## Review record

**Historical review.** The canvas review added 38 checks to the 167-ID
baseline at `42560b6`, reusing the [engine](../contract-audit.md) and
[agent](agent-contract-map.md) fixtures. The [integration audit](../end-to-end-audit.md)
then examined those 205 checks together. See the [matrix](../../../PROGRESS/matrix.md)
for subsequent additions including GUI-LAYOUT-014.

Parallel Luna research covered onboarding, layout, windows, events, sources
and [early sketches](mockups/README.md). Independent reviews led to copy-only
onboarding, local layout ownership, monitor recovery, separate event streams,
revocation, bounded Follow, caller-scoped undo, command review and clearer
window sketches. A final Luna review clarified the default preset and how
to count first-launch actions. The reviews examined designs and sources.
The [native Blood UI decision](../../decisions-made/native-storage-and-ui.md#editor)
and [integration runs](../../../PROGRESS/work.md) came later.
