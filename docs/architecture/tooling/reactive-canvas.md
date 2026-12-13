# Ichor reactive canvas

**Proposed GUI direction, not an approved architecture decision or implementation.** Ichor remains a general-purpose 2D/3D code-first engine in Blood. The GUI is a visual collaborator on the same [authoritative backend](../../decisions-made/engine-control.md) used by the [Agent CLI and development Debug CLI](agent-interface.md). It is not an embedded chatbot, a second engine, or a prerequisite for building games.

## Design intent

The initial workspace contains a blank canvas, a visible command search at the top, connection status, and copyable onboarding prompts. No permanent crowded toolbar, hierarchy, inspector, console or asset browser occupies the canvas. A person can follow an agent moving a character even with the scene closed.
The [accepted edit rule](canvas-events.md#showing-an-accepted-edit) puts the
emphasis on the visible object or field. For an offscreen edit it uses a
quiet cue in the command bar and leaves closed panels closed. Builds and tests can surface their own
status cards.

The command bar reaches every tool. Follow can be scoped to a session or
client, paused or disabled. Its starting preference remains open. People can
keep a manual workspace, pin panels or reduce motion independently.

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
| Personal layout and view preferences | GUI-owned user workspace | Persistent per person/device or explicitly portable profile; not a game asset or engine transaction. Panel camera/scroll/filter conventions are view-local unless explicitly bound to authored state. |
| Temporary activity presentation | Local GUI policy | Suggestions and ephemeral panel instances keyed to semantic activity; may be muted, dismissed or discarded without changing project state. |

Disconnection freezes projected data with stale/unknown markers. Reconnect follows the engine snapshot/cursor contracts; a resumed change stream must not treat earlier activity as new work. There is no direct agent-to-GUI mutation channel. Agent-supplied labels, descriptions and file contents are data; no event can execute a command, change user preferences, steal focus, or grant capabilities. A GUI plugin contributes a typed, capability-filtered tool descriptor, but cannot open arbitrary UI in response to untrusted text.

Do not drive the canvas from every RPC or simulation tick. Presentation reacts to bounded, authorized semantic events or explicit human command, coalesces activity, and renders recent changes at stable observation points. A failed edit is a diagnostic, not a provisional authoritative object. Motion is an optional visual treatment of committed change, never a state transition oracle. Development-only operations remain gated at the backend even when debug panels are present.

## Command bar

Click the visible top search or focus it with the configurable shortcut. Both pointer and keyboard paths reach the same results. It lists all **available** editor tools registered for the current target/profile, including plugin-provided tools, and displays optional unavailable tools with an authorized reason when useful without leaking hidden operations. Discover the tool's operation/schema/effects from the same catalog as the CLI, plus GUI-local panel descriptors; do not invent a second game API.

| Search result | Default action |
| --- | --- |
| Open scene, inspector, asset browser, timeline, test report, logs, profiling | Open/focus existing compatible panel or choose new instance explicitly |
| Locate object, asset, command or recent activity | Resolve scoped semantic identity; preview target and freshness |
| Run validated project operation, build, capture or test | Open typed parameter / confirmation UI; show target, consequences and pending result |
| Layout or preference action | Apply GUI-local action, never mutate engine state |
| Dev-only diagnostic | Show only when authorized/build-supported; use explicit typed request |

Search ranks exact tool name/alias, category and project context, then recent usage; no agent transcript required. Results explain disabled states and keyboard navigation. Enter on a search hit opens/focuses a tool or prepares a typed operation; it must not implicitly perform an irreversible or rule-bypassing action. Explicit submit is a separate user action. All invoked engine mutations carry the canonical revision/observation/idempotency rules and return actionable conflict or validation results.

The command bar includes “Copy agent onboarding”, “Pause following”, “Resume following”, “Agent Activity”, “Restore personal layout”, “New panel window” and “Reduce motion”. Offer [Zoom Panel / Restore Layout](canvas-layout.md#zoom-panel--restore-layout) as a reversible window-local toggle, distinct from recovering the saved profile. Every contextual panel has a stable tool identity and can be opened manually regardless of whether it currently appears.

## Editing together

When a person starts an inspector edit, the panel retains the read revision/observation and a local draft. The visible committed value remains distinguishable from the draft. Agent edits update the committed projection but do not replace a focused draft; a changed dependency is labelled as a conflict candidate, even if the agent edited a different field under target-level optimistic concurrency. On submit use the canonical transaction and idempotency key, not immediate widget side effects. A successful reply and corresponding event may arrive either order; reconcile by transaction identity exactly once. An error keeps the draft, shows expected/current authorized values and offers refresh-and-reapply, abandon, or a declared schema merge only. No silent retry or guessed merge.

Undo in a panel means an eligible compensating transaction scoped to project/session/world and client intent; the backend validates dependent identities/references and may return a conflict. The activity item identifies the author and transaction; the current proposal supports undo of the caller’s most recent eligible transaction only. A selected agent edit can be inspected or compared and a new explicit compensating edit proposed; targeted cross-client undo would require its own authorized backend contract and is not assumed. Layout actions have independent GUI-local undo/reset if offered, never call engine undo. A history click is a read/selection action, not a restore command.

## Explore the design

| Focus | Proposal |
| --- | --- |
| Interaction concepts, onboarding, activity and ergonomics | [Canvas experience](canvas-experience.md) |
| Layout, docking and window ownership | [Canvas layout](canvas-layout.md) |
| Typed events, panel activation and synchronization | [Canvas events](canvas-events.md) |
| Research and tradeoffs | [Reactive canvas research](../../research/reactive-canvas.md) |
| Search, reuse and personal layout alternatives | [Panel research and prototype questions](../../research/editor-panels.md) |
| Fixture and contract coverage | [Canvas acceptance map](canvas-contract-map.md) |
| Visual sketches | [Mockup gallery](mockups/README.md) |

## Integrated review traces

1. **First launch:** no project panels open; copy onboarding prompt for external agent; verify no secret/token in clipboard. Manually open a tool via command bar. No embedded chat is required.
2. **Agent creates a 2D scene:** use the [Agent Activity walkthrough](canvas-experience.md#agent-activity), observe the command-bar cue with the scene closed, then explicitly show the move in the scene and compare local feedback on the next move. GUI and CLI reach the same authorized projection.
3. **Human takes over:** pin inspector, edit field using current revision and observation, show pending/accepted/conflict. A racing agent edit does not overwrite the human's uncommitted input; user can refresh/retry or discard, and undo emits a compensating transaction.
4. **Agent tests/exports:** current preview becomes stale after another edit; diagnostic/build card links to exact source tuple and artifacts. Failed/cancelled jobs never masquerade as successful output. A human selects recent activity to inspect historical results without editing or resetting state.
5. **Multi-window:** pin and dock two views, duplicate one with independent camera, detach a preview to another monitor, disconnect monitor and restore accessible placement. Transient agent panels never overwrite saved personal geometry. Quiet mode suppresses auto-reveal while preserving activity and manual tools.

## Interface acceptance

| ID | Acceptance (proposed) |
| --- | --- |
| GUI-CMD-001 | For each available registered tool in a versioned fixture catalog, find it by canonical name and declared alias using the command bar, open the correct panel/action form with the same capability scope. Missing or unauthorized commands are not actionable; no panel is required to be permanently visible. Run the [Agent Activity search and reuse case](canvas-contract-map.md#character-comparison-fixture). |
| GUI-CMD-002 | Search/keyboard selection alone cannot trigger an engine mutation. Submit a typed action, inject stale project revision or world observation, and verify the same canonical SES conflict/no-change oracle as CLI; after authorized refresh and explicit resubmit both views converge. |
| GUI-CMD-003 | A plugin catalog change updates discoverable entries without silently closing a user-pinned panel or invoking a removed tool; unavailable stale panel reports reason and offers manual recovery. Reuse SES-CATALOG-013 and AG-DISC-003. |

No dependency, rendering toolkit, docking library, platform, windowing API or Blood-specific UI implementation is selected. Player-facing UI remains a distinct engine subsystem; share foundations where reasonable, not editor panel semantics. Performance and accessibility claims require preregistered fixtures, device profiles, usability tests and actual Blood/toolchain evidence.
