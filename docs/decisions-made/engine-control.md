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
Review [Follow’s initial setting and panel reveal policy](../architecture/decision-queue.md)
separately from [who may grant reversal rights and how long inverses last](../open-questions/tooling/shared-session.md).

**Runtime boundary.** Expose developer operations such as inspecting a scene, editing an object, pausing, and stepping. Keep per-frame physics, drawing, and audio inside the runtime. This lets tools control an engine running without a GUI while preserving direct calls in timing-sensitive code.

[JSON-RPC 2.0](https://www.jsonrpc.org/specification) specifies messages.
Transport and framing stay open. The [delivery boundary](../architecture/tooling/session-design.md#control-and-preview-data)
limits what may be tried outside the command path.

[Shared-session design questions](../open-questions/tooling/shared-session.md)
