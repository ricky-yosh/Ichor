# Ichor reactive canvas

**Interaction proposal within the [accepted workspace model](../../decisions-made/editor-workspaces.md).** Ichor remains a general-purpose 2D/3D code-first engine in Blood. The GUI is a visual collaborator on the same [authoritative backend](../../decisions-made/engine-control.md) used by the [Agent CLI and development Debug CLI](agent-interface.md). It is not an embedded chatbot, a second engine, or a prerequisite for building games.

## Design intent

The initial workspace contains a blank canvas, a visible command search at the top, connection status, and copyable onboarding prompts. The [single contextual toolbar](canvas-experience.md#workspace-controls) belongs to a working window. The welcome screen needs no hierarchy, inspector, console or asset browser. A person can follow an agent moving a character even with the scene closed.
The [edit feedback rule](canvas-events.md#showing-an-accepted-edit)
keeps committed state and Activity live. Follow adds local emphasis or a
quiet offscreen cue. An ordinary edit never opens a tool or changes the
user's view. A build or test updates [status and Activity](canvas-events.md#review-a-job-result).

The command bar reaches every tool. [Agent Follow](canvas-events.md#showing-an-accepted-edit)
starts off. Users can enable it for a scope, pause it or turn it off. People can
keep a manual workspace, retain views locally and reduce motion independently.

## Architecture and ownership

```text
External agent → Agent CLI / Debug CLI ──┐
Human → command bar / panel edit ────────┼→ typed backend operations
                                         └→ authoritative project/world/jobs
                                                      │
                          authorized snapshots + typed change streams
                                                      ↓
                               GUI projection and freshness model
                                                      ↓
                         semantic activity + presentation policy
                              ↙                       ↘
                     personal layout            temporary suggestions
                              ↘                       ↙
                           independent panel views / windows
```

The projection/cache logically separates three layers:

| State | Authority | Scope and lifetime |
| --- | --- | --- |
| Project, simulation, job and content state | Engine backend | Defined by target revision, safe-point observation, identities and content generation; all mutations use typed validation and retry semantics. |
| Personal layout and panel view state | GUI-owned user workspace | Private per person, device and project. Only explicitly [sanitized templates](personal-layouts.md) transfer arrangement. Panel camera/scroll/filter conventions are view-local unless explicitly bound to authored state. |
| Temporary activity presentation | Local GUI policy | Local cues and explicitly requested inspections. Dismissal leaves project and job state intact. |

The [saved visual preset](../presentation/presets/inspection.md#workspace-selection)
is shared with the CLI through the backend. Restoring a panel layout does
not choose a graphics tier.

Disconnection freezes projected data with stale/unknown markers. Reconnect follows the engine snapshot/cursor contracts; a resumed change stream must not treat earlier activity as new work. There is no direct agent-to-GUI mutation channel. Agent-supplied labels, descriptions and file contents are data; no event can execute a command, change user preferences, steal focus, or grant capabilities. A GUI plugin contributes a typed, capability-filtered tool descriptor, but cannot open arbitrary UI in response to untrusted text.

Do not drive the canvas from every RPC or simulation tick. Presentation reacts to bounded, authorized semantic events or explicit human command, combines repaints after applying commits, and renders recent changes at stable observation points. A failed edit is a diagnostic, not a provisional authoritative object. Motion is an optional visual treatment of committed change, never a state transition oracle. Development-only operations remain gated at the backend even when debug panels are present.

## Command bar

Click the visible top search or focus it with the configurable shortcut. Both pointer and keyboard paths reach the same results. It lists all **available** editor tools registered for the current target/profile, including plugin-provided tools, and displays optional unavailable tools with an authorized reason when useful without leaking hidden operations. Discover the tool's operation/schema/effects from the same catalog as the CLI, plus GUI-local panel descriptors; do not invent a second game API.

| Search result | Default action |
| --- | --- |
| Open scene, inspector, asset browser, timeline, test report, logs, profiling | Open/focus existing compatible panel or choose new instance explicitly |
| Locate object, asset, command or recent activity | Resolve scoped semantic identity; preview target and freshness |
| Run validated project operation, build, capture or test | Open typed parameter / confirmation UI; show target, consequences and pending result |
| Layout, Follow or reduced motion | Change only the local view or layout profile |
| Workspace graphics preset | Show the [shared preference](../presentation/presets/inspection.md#workspace-selection). Save only on explicit submit through the backend. |
| Dev-only diagnostic | Show only when authorized/build-supported; use explicit typed request |

Search ranks exact tool name/alias, category and project context, then recent usage; no agent transcript required. Results explain disabled states and keyboard navigation. Enter on a search hit opens/focuses a tool or prepares a typed operation; it must not implicitly perform an irreversible or rule-bypassing action. Explicit submit is a separate user action. All invoked engine mutations carry the canonical revision/observation/idempotency rules and return actionable conflict or validation results.

Expose [workspace placement and shortcut customization](canvas-experience.md#workspace-controls)
and [named layout actions](personal-layouts.md#three-different-actions) in search.
**Open project** resumes the last working layout. Offer **Save named layout**,
**Recall named layout**, **Share template** and **Import template** separately.
[Zoom Panel / Restore Layout](canvas-layout.md#zoom-panel--restore-layout)
only toggles the temporary overlay in the current window.

Include Copy agent onboarding, Agent Activity, [Follow, Pause and Resume](canvas-events.md#showing-an-accepted-edit),
New panel window, Reduce motion, [Focus mode](canvas-experience.md#accessibility-and-reduced-distraction)
and native fullscreen separately. Every contextual panel has a stable tool
identity and a manual open route even when hidden.

## Editing together

When a person starts an inspector edit, the panel retains the read revision/observation and a local draft. The visible committed value remains distinguishable from the draft. Agent edits update the committed projection but do not replace a focused draft; a changed dependency is labelled as a conflict candidate, even if the agent edited a different field under target-level optimistic concurrency. On submit use the canonical transaction and idempotency key, not immediate widget side effects. A successful reply and corresponding event may arrive either order; reconcile by transaction identity exactly once. An error keeps the draft, shows expected/current authorized values and offers refresh-and-reapply, abandon, or a declared schema merge only. No silent retry or guessed merge.

Selecting a history row only inspects it. Ordinary Undo remains scoped to
the caller. To [reverse an agent edit](session-design.md#reversing-an-agent-edit),
review the transaction and explicitly submit the permitted action. Show
the new revision or conflict. Layout reset never calls engine Undo.

## Explore the design

| Focus | Owner and scope |
| --- | --- |
| Interaction concepts, onboarding, activity and ergonomics | [Canvas experience](canvas-experience.md) |
| Layout, docking and window ownership | [Canvas layout](canvas-layout.md) |
| Typed events, panel activation and synchronization | [Canvas events](canvas-events.md) |
| Research and tradeoffs | [Reactive canvas research](../../research/reactive-canvas.md) |
| Search, reuse and personal layout alternatives | [Panel research and prototype questions](../../research/editor-panels.md) |
| Fixture and contract coverage | [Canvas acceptance map](canvas-contract-map.md) |
| Editor states and transitions | [Design catalog](../../design/README.md) |

## Integrated review traces

1. **First launch:** no project panels open; copy onboarding prompt for external agent; verify no secret/token in clipboard. Manually open a tool via command bar. No embedded chat is required.
2. **Agent creates a 2D scene:** use the [Agent Activity walkthrough](canvas-experience.md#agent-activity), enable Follow and observe the command-bar cue with the scene closed, then explicitly show the move in the scene and compare local feedback on the next move. GUI and CLI reach the same authorized projection.
3. **Human takes over:** pin the inspected object, edit a field using current revision and observation, show pending/accepted/conflict. A racing agent edit does not overwrite the human's uncommitted input; user can refresh/retry or discard, and undo emits a compensating transaction.
4. **Agent tests/exports:** current preview becomes stale after another edit; diagnostic/build card links to exact source tuple and artifacts. Failed/cancelled jobs never masquerade as successful output. A human selects recent activity to inspect historical results without editing or resetting state.
5. **Multi-window:** dock two views in one workspace, duplicate one with independent camera, detach a preview to another monitor, disconnect monitor and restore accessible placement. Job status changes preserve saved geometry. Quiet presentation suppresses emphasis while preserving Activity and manual tools. Exercise [native return](workspace-witnesses.md#detach-and-recover).

## Interface acceptance

| ID | Acceptance (proposed) |
| --- | --- |
| GUI-CMD-001 | For each available registered tool in a versioned fixture catalog, find it by canonical name and declared alias using the command bar, open the correct panel/action form with the same capability scope. Missing or unauthorized commands are not actionable; no panel is required to be permanently visible. Match [native shortcut, menu and pointer dispatch](workspace-witnesses.md#route-one-command) through customization and revocation. Run the [Agent Activity search and reuse case](canvas-contract-map.md#character-comparison-fixture). |
| GUI-CMD-002 | Search/keyboard selection alone cannot trigger an engine mutation. Submit a typed action, inject stale project revision or world observation, and verify the same canonical SES conflict/no-change oracle as CLI; after authorized refresh and explicit resubmit both views converge. |
| GUI-CMD-003 | A plugin catalog change updates discoverable entries without silently closing a user-pinned panel or invoking a removed tool; unavailable stale panel reports reason and offers manual recovery. Reuse SES-CATALOG-013 and AG-DISC-003. |

The [Rune editor](../../decisions-made/native-storage-and-ui.md#editor)
uses Blood's native UI. The [current controls](../../../editor/README.md)
show the beta path. Docking policy, visual targets and target qualification
remain open. Check performance and accessibility with registered fixtures
on the claimed devices. [Player UI](../presentation/ui.md) has its own
controls and acceptance checks.
