# Reactive blank-canvas GUI experience

Use the accepted [workspace model](../../decisions-made/editor-workspaces.md)
and [shared authority](agent-interface.md). Specific onboarding, layouts,
keys, wording and measures below are proposals. The [implementation walk](../../design/audit/README.md)
separates current behavior from these targets.

## Product shape

The first screen is intentionally an empty canvas, not a dashboard full of
panels. A project becomes legible through a few progressively revealed lenses:

| Concept | Interaction model | Strength | Cost / risk |
| --- | --- | --- | --- |
| **Quiet Canvas** (recommended default) | Canvas at center; a narrow context rail appears only after selection; command search stays visible at the top | Lowest visual noise; spatial work feels direct; good for a new user | Hidden affordances need strong focus cues and onboarding |
| **Split Lens** | Canvas plus persistent outline/inspector columns, each collapsible | Discoverable for scene editing and inspection; efficient for expert comparison | More chrome competes with the work; narrow screens need responsive collapse |
| **Orbit/Timeline** | Canvas is the hub; a bottom timeline and radial context actions open for simulation/debug | Makes time, selection, and jobs visible without modal dialogs | Radial actions can be hard to learn and keyboard users may prefer linear lists |

These are proposed **panel layouts**. Quiet Canvas is the suggested
starting arrangement. All use the same [workspace navigation](#workspace-controls),
initially integrated in the header. Split Lens and Orbit/Timeline arrange panels for editing
and debugging. Switching layouts preserves Follow, access rights and the
[workspace graphics preset](../presentation/presets/inspection.md#workspace-selection)
selection. [Follow starts off](canvas-events.md#showing-an-accepted-edit).

### Workspace controls

Start a project workspace with **integrated header tabs** and top command
search. Keep search available in normal mode, even during Maximize.
Show the project name as a plain label. Use a separate action for project
switching. Distinguish workspace tabs, active pane and that pane’s editor
tabs visually and semantically. Changing navigation preserves editor IDs,
input, camera and selection.

For the [placement studies](../../design/catalog-navigation.md) use these
reversible starting choices. Derive breakpoints from measured labels,
scaled controls and usable space. Keep the actual names accessible.

- Persist integrated, separate top strip, bottom strip or left/right rail
  locally. At narrow widths keep a current-workspace indicator and named,
  searchable overflow. A compact rendering never changes the saved choice.
- For a side rail reserve a compact strip. Expand labels as an overlay
  by default to avoid moving panes. Offer reserved width for sustained use.
  In retractable mode the collapsed strip becomes an accessible edge target.
  Allow deliberate reveal by pointer, keyboard and search. Hold while in use,
  dismiss on Escape and restore focus. Block hits through the overlay.
  Keep a reachable chooser if expansion would cover active input or controls.
- Start split panes with persistent editor labels and a focus indicator.
  Reveal secondary controls on focus as well as hover, in reserved space.
  Keep a named keyboard route in compact mode. UI-096 still needs a
  [distinct comparison](../../design/revisions.md#revision-rulings).

Use **one bottom-centered toolbar per workspace window**. Center against
the whole client width, including docks and rails. Reserve vertical space
above bottom navigation. Keep the active editor label. Change tools and
label in place. Never repeat the toolbar in each pane. A menu, toolbar
or search retains the invoking context. Restore legal focus on dismissal.
Reject stale actions when the editor, target or access changes. Provide
a named overflow with every applicable action, disabled reason and return
route. Keep status and drafts clear. Check [routing](workspace-witnesses.md#route-one-command).

### Native shortcuts

Use one command ID and current enablement for search, toolbar, native menu
equivalents and key dispatch. Resolve platform modifiers and keyboard
layout in the active Rune window. No system-wide capture. The following
defaults are candidates for host tests. Preserve Command-K on Mac and
Control-K elsewhere for search, plus `/` in idle non-text canvas context.
Try Command-Shift-Option-Z on Mac and Control-Shift-Enter elsewhere for
Maximize. Keep the host’s standard editing, window and fullscreen commands.

Provide a searchable command and key list with context, effective binding,
source and conflicts. Capture only during explicit remap. Show the
platform’s key names in menus and hints. Allow change, clear, cancel,
reset one or reset all. Save confirmed overrides privately by principal,
device and platform, independent of project and layout. Reject known
reserved keys. Require explicit reassignment for overlapping contexts.
Retain inaccessible or removed commands as inactive without leaking names
or assigning their binding to another action. Revalidate after layout,
locale, keyboard or tool changes. Explain conflicts and leave search usable.

Respect [input ownership](canvas-layout.md#reactive-panels-and-focus),
including IME, text, modal, capture and Play contexts. Escape dismisses only
the innermost eligible scope. Deduplicate native menu and key delivery.
One key press opens one review or triggers one local action. Never auto-repeat
Apply, Undo or toggles, send gameplay input too, or skip confirmation.
[Current keys and host limits](../../design/audit/foundation.md#keyboard-focus-and-accessibility)
still need real-device checks.

### Blank-canvas states

The canvas has a finite state machine rather than an empty void:

1. **Welcome** — one sentence, one Copy prompt affordance plus three project/session actions, and a keyboard hint.
2. **Connected** — project/session identity, current revision, and an honest
   “nothing selected” state.
3. **Working** — a bounded progress strip for a job or transaction; the canvas
   remains usable for reads.
4. **Stale** — a visible revision badge and a resnapshot action; never silently
   repaint a selected object as current.
5. **Unavailable** — capability, device, or artifact limitation with a legal
   next action; “not available” is not rendered as an empty scene.

The canvas should show coordinate axes, grid, and selection bounds only when
the active view needs them. The first frame is calm: no decorative scene,
animated demo, unsolicited telemetry, or persistent assistant panel.

## Core interaction flows

### First open: from blank to useful

1. The user chooses **Open project**, **Create from template**, or **Connect to
   running session**. The welcome card states which operation will occur and
   the project path/identity before confirmation.
2. The GUI reads a bounded snapshot and operation catalog. It displays project
   identity, revision, content generation, and session status in the status
   strip; it does not infer a default world from stale local context.
3. An optional nonblocking first-run walkthrough highlights canvas, command bar, copy onboarding prompt, and status
   strip in four steps. Every step is skippable (one Skip action), replayable from Help, and usable with keyboard focus; it does not open or persist panels, and skipping keeps focus on the previous control.
4. Selecting an object updates the [Inspector](#inspect-edit-and-recover).
   A context rail could offer inspect, frame, rename and edit where allowed. A mutation
   preview names target, expected revision, fields, and resulting operation.
5. Commit returns transaction/revision evidence. The canvas animates selection
   feedback only after the accepted result arrives; lost acknowledgements offer
   **Reconcile**, not a blind retry.

Suggested welcome copy and first-class **Copy prompt** buttons (plain text, never credentials):

> Start with one clear surface. Open a project or connect an external AI agent. Use the command bar to find any tool.

**Copy prompt — connect and inspect**

> You are collaborating with me in Ichor. In the local project, discover the available Ichor Agent CLI commands and typed schemas; confirm project/session identity before making changes. First report what is connected and what you can inspect. Use bounded structured output and explicit revision/observation preconditions. Do not guess paths, credentials, or capabilities.

**Copy prompt — create a first scene**

> Help me create a simple original 2D scene in Ichor. Discover the CLI and confirm the intended project. Use normal authoring operations, plan and validate an atomic batch, then apply only within the task I authorize. Report the accepted transaction and resulting revision; request a pinned preview if available. If a conflict occurs, stop and read the latest state before proposing another edit.

The welcome surface offers plain text preview and copy, plus manual Open/Create/Connect; it does not send text, launch a process, configure credentials or attach a debug capability automatically. Copy feedback is a quiet status message. Context-tailored prompts include only authorized project/session identifiers explicitly selected by the user; no token, private path, secret or full catalog is embedded.

### Command bar: verbs, not conversation

Click the top search or use its [current shortcut](#native-shortcuts).
It is a typed action launcher backed
by the discoverable catalog, not a chat box. It supports operation names,
project nouns, recent safe actions, and parameter forms; it must show required
capabilities, target, expected revision, and whether an action reads, edits, or
starts a job. It never invents an operation or silently fills a stale target.

Example command-bar copy:

> Search actions — “inspect selected”, “frame camera”, “capture preview”…

On selecting an edit:

> Rename `Door` → `Front Door`  ·  edits project revision 41  ·  Review changes

External AI agents are independent clients using the same CLI/RPC contract. The baseline is copy/paste into the user’s chosen external agent, not launching or embedding it. A future optional configured launch would be a deliberate user action and needs its own permission model. The GUI sends
no hidden transcript or implicit authority. A handoff card should say:

> Copy this bounded task brief into your chosen agent. The brief names the selected project/session and revision, and asks the agent to discover its actual permitted operations. You can inspect accepted work here or ask for a plan first.

Copying text grants no authorization and creates no network handoff; clipboard text itself cannot be revoked. The backend separately authenticates the agent client. An authorized agent may execute normal CLI transactions without a GUI review requirement. The GUI displays accepted changes and optional read-only plan previews; human mutations still use the same validation and explicit submit boundary.

### Agent Activity

1. Type **Agent Activity** in the visible top search and choose the result
   with Enter or a click. Open one Activity panel in this workspace. Choosing
   it again focuses that same panel, even if docked elsewhere. No dedicated
   Activity button is needed.
2. Filter to the agent and optionally choose **Pin Activity**. This keeps
   the filtered list live as new transactions arrive. It never freezes a row
   or saves comparison values. Unpin to release the placement.
3. Keep typing in another tool while the agent moves Mira from X = 2 to 8.
   Activity updates. With Follow enabled, see the [local emphasis or quiet
   search-bar cue](canvas-events.md#showing-an-accepted-edit). No window opens.
4. Choose **Show in Scene** (**Show on Map** for a map) on the row to inspect
   the retained move in the canonical view. An optional **Pop out change**
   inspects only that transaction in a separate read-only window. Neither
   action changes the project or runs the game.

### Inspect, edit, and recover

- Pick on a compatible displayed frame or use the keyboard or outline.
  Scope to editor, target, generation and revision. Show selection,
  committed fields and an option for more authorized detail. Distinguish
  omitted, unknown and denied values. An empty hit or explicit clear
  deselects locally. Dismiss an idle unpinned card. Deselecting, changing
  tools or hiding cannot discard or apply a draft.
- [Place the card](inspector-continuity.md#place-the-card) near the
  selection without covering it, moving the camera or changing zoom.
  Keep manual placement predictable. Offer compact controls, details,
  docking, hiding and native detach. Preserve the same fields and draft.
  Hold unfinished input still. If it becomes unreachable, offer
  [explicit recovery](inspector-continuity.md#hold-unfinished-input).
- An **Inspector pin** binds this editor to the inspected identity and
  generation. Another selection cannot retarget it. Unpin explicitly.
  Keep unresolved input bound to its original target. Clear a deleted
  selection, mark the old target unavailable and reject late picks.
  A new object of the same name cannot inherit its pin, draft or command.
- Capture editable value, field identity and base revision. Show validation
  and diff. Apply requires the current target, access and a reviewed plan.
  For another human’s or agent’s write to the same field, show permitted
  actor, field, base, mine and saved values with revision and outcome.
  Keep text and composition. If details are hidden say what is unavailable.
  Distinguish a separate field or object change from that conflict. Even
  then, invalidate a stale plan and check dependencies before submitting.
- [Resolve the exact change](inspector-continuity.md#resolve-the-exact-change)
  before replacing a draft or deleting its target. No guessed merge.
  A second race reopens review. Handle [pending outcomes](canvas-events.md#coalescing-concurrency-and-disconnect)
  and [revocation](canvas-layout.md#personal-independence-and-collaboration-boundaries)
  before resuming. Test [pins and concurrent writes](workspace-witnesses.md#select-pin-and-resolve)
  and [private recovery after a crash](draft-recovery.md).
- Ordinary Undo targets your own work. To [undo an agent change](session-design.md#reversing-an-agent-edit),
  review the selected transaction, submit explicitly, then inspect Redo.
  Denial or conflict preserves the current state.

### Run, capture, and diagnose

Expose run, pause, step, capture, replay and job actions through the same
window toolbar or search. The suggested run strip is a context of that
toolbar. It is absent at first launch. Require actual backend capabilities,
including development-only controls. Show queued, running and terminal
state, manifest, input revision and cancellation. Keep [result review](canvas-events.md#review-a-job-result)
available through Activity and search. Detailed logs and artifacts open only
on a deliberate request. A capture labelled historical/stale stays
labelled stale even if the canvas has advanced. Compare the [project and
running inputs](inspector-continuity.md#edit-beside-play) before reporting adoption.

## Text wireframes

Early copy and hierarchy sketches. Use the [current references](../../design/README.md)
and [workspace controls](#workspace-controls) for placement.

### Quiet Canvas / welcome

```text
┌ ICHOR · No project open · / Search                          ? Help  ◐ A11y ┐
│                                                                          │
│                         [ empty canvas ]                                │
│                                                                          │
│               Start with a project or connect to a session.              │
│                                                                          │
│             [ Copy agent prompt ] [ Open project ] [ Create ] [ Connect ]             │
│                                                                          │
├ Status: disconnected                                      Shortcuts: /  │
└──────────────────────────────────────────────────────────────────────────┘
```

### Selected object / review boundary

```text
┌ Project P · rev 41 · content cg-7 · ● connected       / Search     ? ┐
│ Outline ▸             canvas: selected Door                            │
│  Scene                 ┌──────────────────────────────┐                 │
│   ▾ Room               │             ◇ Door           │  Context rail   │
│     Door  ◉            │                              │  Door           │
│                        └──────────────────────────────┘  [Inspect]      │
│                                                     [Frame] [Rename]     │
│                                                     [Edit…]              │
├ Draft: Door → Front Door · expected rev 41 · [Review diff] [Apply]      │
└ status: ready · selection target door-17 · revision 41                  ┘
```

### Command bar and external handoff

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ /  inspect selected                                                     × │
│    Inspect selected object     read · target Door                        │
│    Capture preview             job · needs renderer                       │
│    Copy external-agent task brief                                 │
├──────────────────────────────────────────────────────────────────────────┤
│ Agent handoff: selected Door, rev 41, allowed catalog (12 ops)            │
│ [Copy bounded task brief] [Cancel]                │
└──────────────────────────────────────────────────────────────────────────┘
```

## Accessibility and reduced distraction

The GUI exposes a semantic tree for canvas objects, selection, landmarks,
status, progress, errors, and operation outcomes. Keyboard navigation must
have a visible focus ring, a linear order matching the visual order, escape to
close transient surfaces, and a documented shortcut map. Canvas interactions
have equivalent outline/list actions; color is never the only stale, selected,
error, or capability signal. Names and roles are localized strings separate
from object IDs, while diagnostics preserve stable IDs.

**Focus mode** reduces distraction independently of Maximize, OS
fullscreen, Follow and the accessibility preferences. Test hiding grid,
decorative motion, minimap, hover previews and noncritical notifications.
Keep command access, focus, selection, revision, errors, progress and
confirmation reachable. Preserve drafts and reserved toolbar position.
No keyboard trap. Do not rewrite a preference when temporarily suppressing
a cue. Honor OS reduced motion, high contrast, text scale, pointer size
and screen readers in every mode. Never rely on sound alone.

## Measurement plan and proposed contract checks

Reuse semantic focus and input observation techniques from
[player UI](../presentation/ui.md) and the agent UX harness. Measure editor
tasks under the GUI contracts independently of gameplay actions. Each study records build,
catalog, project/content revisions, input method, accessibility settings,
viewport, panel layout, graphics settings and task fixture. Report median/p90/p95, success,
unsupported/incomplete, and recovery separately; do not collapse them into a
single “ease” score.

| ID | Proposed measurable assertion |
| --- | --- |
| `GUI-UX-001` | With a fresh GUI profile and one existing authorized project/session fixture, at least 29 of 30 runs reach a connected inspectable canvas within 3 user activations: (1) Open or Connect, (2) select the named existing target, (3) confirm displayed project/session identity. Typing/search and optional walkthrough actions are reported separately; disabled walkthrough is the threshold fixture. Unavailable is separately classified; no run creates a hidden project/session. |
| `GUI-UX-002` | For a supported deterministic edit, at least 29 of 30 runs show target, expected revision, diff, and accepted resulting revision before/after commit; stale drafts remain uncommitted. Use the [character comparison fixture](canvas-contract-map.md#character-comparison-fixture) for visible and hidden targets, draft and focus checks, and authorized agent Undo and Redo. Run the [Inspector comparison](workspace-witnesses.md#select-pin-and-resolve) with conflicting and unrelated writes. Repeat from [recovered input](draft-recovery.md#kill-and-reopen) and require explicit review. |
| `GUI-UX-003` | Injected stale revision, lost acknowledgement, capability absence, and expired artifact cases show a stable code/status plus one legal next action in all 30 runs per injected case; no silent retry or current-artifact substitution occurs. |
| `GUI-UX-004` | Command-bar discovery finds a registered read/edit/job operation in p95 ≤ 2 seconds interaction time and ≤ 4 keystrokes after focusing search for a preregistered short alias fixture, while exposing capability and effect before invocation. |
| `GUI-UX-005` | Keyboard-only and screen-reader semantic flows complete open → select → inspect → review → cancel in at least 29 of 30 runs with no focus trap; every canvas-only action has a semantic equivalent. On each [claimed device](../../decisions-made/native-storage-and-ui.md#editor) repeat with the platform screen reader. Record focus, announcements and return after cancel separately from any in-memory semantic snapshot. Cover [compact navigation and native shortcut customization](workspace-witnesses.md#route-one-command), conflict recovery and keyboard alternatives to dragging. |
| `GUI-UX-006` | Focus removes declared distractions and motion while retaining 100% of required focus, revision, error, progress and confirmation signals in an accessibility snapshot. Toggle independently of Maximize, fullscreen and motion preferences in the [running window](workspace-witnesses.md#route-one-command). |
| `GUI-UX-007` | Copy onboarding/brief emits exactly the previewed text and explicitly selected context, no secrets or hidden transcript; zero automatic process launches, connection changes or engine mutations in fixture runs. Agent transactions are separately authenticated and reflected without a GUI gate. |
| `GUI-UX-008` | Quiet Canvas, Split Lens and Orbit/Timeline show the same committed revisions, transactions, job states and artifact freshness. Switch the active editor and compare [toolbar context](workspace-witnesses.md#route-one-command). Check [quiet job completion and explicit review](canvas-contract-map.md#job-results-without-interruption). Compare [project edits with pinned run inputs](inspector-continuity.md#edit-beside-play). Run the [layout and graphics isolation check](../presentation/presets/inspection.md#layout-and-graphics-isolation) with the same personal profile. |
| `GUI-UX-009` | Exercise [Point & Tell](point-and-tell.md) on a scene surface and a real replay moment with speech and typing. Show target, attachment and reach. Change camera or replace geometry between display and pick. Resolve the displayed occurrence or require reselection. Correct without repeating the instruction. Check pending and acknowledged choices against the second client's reference. Deny microphone access and complete the typed path. No implicit edit. |
| `GUI-UX-010` | Take control of the [playable proposal](playable-previews.md), cross the doorway and inspect the live view from a second client. Require distinct trial and live state. Show an admission refusal without taking focus or changing the live view. Discard, then repeat with explicit accept. Only acceptance shows the reviewed edit once in Activity. Restore the prior layout, focus, camera, selection and draft on exit. |
| `GUI-UX-011` | In the selected [music workflow](music-authoring.md), compose and audition a phrase, reopen it and revise its ending. Compare [saved, failed cook, published and adopted states](song-and-level.md) with the CLI. Hear the chosen revision in the game on an authorized device. Match the auditioned revision. A late old render cannot replace it or overwrite an unfinished edit. |

### Open decisions

Review the proposed Quiet Canvas starting arrangement and exact canvas
semantic-tree granularity separately from the approved [workspace defaults](../../decisions-made/editor-workspaces.md#owner-clarifications).
For the first comparison keep a bounded, private list of recent command IDs
per profile, reauthorized before display. Exclude parameters and search text.
Use copy-only agent handoff and the [workspace host cases](workspace-witnesses.md).
Keep thresholds provisional until fixtures, devices and a baseline are pinned.
