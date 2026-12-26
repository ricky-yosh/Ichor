# Share one JSON-RPC interface across engine tools

**Direction agreed December 7, 2026.** The engine backend owns the running session. The CLI and GUI operate on that session through a common discoverable, typed JSON-RPC contract and synchronize their views with backend state. Creating, inspecting, editing, testing, and debugging games must work without operating the GUI. An agent can use the CLI to inspect or edit the same scene a person has open in the GUI.

**Delivery order.** Build the Blood backend, regular CLI and separate
development-only [Debug CLI](../architecture/tooling/agent-debug.md) first.
The regular CLI never gains Debug powers. The development backend checks
named capabilities even for direct requests. A test may move a character
past a locked door. [Release builds](../architecture/tooling/session-design.md#release-rejection)
exclude the handlers and reject the request without changing state.

**Human control.** The later editor shows authorized agent commits live.
Ordinary edits preserve personal layout, focus, drafts, camera and selection.
People can inspect the work and explicitly undo or redo eligible changes.
See [edit feedback](../architecture/tooling/canvas-events.md#showing-an-accepted-edit)
and [history permissions](../architecture/tooling/session-design.md#concurrent-edits-undo-and-redo).
The [editor decision](editor-workspaces.md#owner-clarifications) settles Follow
and result review. [Who may grant reversal rights and how long inverses last](../open-questions/tooling/shared-session.md)
are separate session questions.

## Pausing a live world

**Agreed 22 December 2026.** Pause freezes simulation time and the tick.
The editor stays responsive. People can inspect the world and make
authorized live edits. Moving a door must be visible without stepping
physics or gameplay, consuming input or changing the saved level.

Queueing input only appends it for a future tick. A successful Step advances one fixed
tick, consumes the input due for that tick once and leaves the world paused.
See the [control boundary](../architecture/tooling/session-design.md#pause-and-step)
and [paused door check](../architecture/tooling/agent-debug.md#paused-door-check).
The [failed tick policy](../architecture/runtime/step-recovery.md) is proposed.

## Runtime boundary

Expose developer operations such as inspecting a scene, editing an object,
pausing and stepping. Keep per-frame physics, drawing and audio inside
the runtime. Tools can control a headless engine through the same service.

[JSON-RPC 2.0](https://www.jsonrpc.org/specification) specifies messages.
Transport and framing stay open. The [delivery boundary](../architecture/tooling/session-design.md#control-and-preview-data)
limits what may be tried outside the command path.

[Shared-session design questions](../open-questions/tooling/shared-session.md)
