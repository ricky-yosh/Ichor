# Authoring and debugging a shared engine session

**Agreed direction.** The backend owns session state. The CLI offers the full development workflow headlessly, the GUI presents that state visually, and a separate development-only debug CLI exposes explicit diagnostic overrides. Performance-critical engine calls stay inside the runtime. [Engine control decision](../../decisions-made/engine-control.md)

| Workflow | Proposed observable result |
| --- | --- |
| Create | Create a project, register a game system, import a scene, and place an object. Return IDs, build diagnostics, and changed files. |
| Inspect and edit | Query selected fields, commit, inspect, undo and redo through the backend. Check [live feedback](canvas-events.md#showing-an-accepted-edit) in the editor later. |
| Test | Start an isolated session, supply input, advance controlled time, and assert on state or captured output. Return failures as data. |
| Debug | Pause at a tick, dump selected state, apply a named override, step, and compare observations. Include the override in the session trace. |

Start with [regular CLI and Debug CLI](agent-interface.md) on the Blood
backend. Check [session transactions](session-design.md) and [replay](verification-design.md)
headlessly. The [reactive canvas](reactive-canvas.md) adds a client at
[M6](../../../PROGRESS/milestones.md#dependency-dag).

[Thin frontend integration and native viewport](frontend-integration.md)

**Protocol design to evaluate.** Describe parameter, result, and error schemas once and expose the available methods at runtime. OpenRPC provides a discoverable schema format. Bevy Remote demonstrates world queries, mutation, and reflection over JSON-RPC. Compare schema generation from registered operations with maintaining an explicit versioned contract before choosing tooling. [OpenRPC](https://open-rpc.org/) · [Bevy Remote](https://docs.rs/bevy/latest/bevy/remote/index.html)

**Build boundary.** See [disposable Debug setup](agent-debug.md#disposable-test-setup)
and [release rejection](session-design.md#release-rejection). The ordinary
CLI can offer [Copy Diagnostics](copy-diagnostics.md) without Debug.
[Compare the options and evidence](../../research/debug-and-diagnostics.md).
Keep render buffers and audio streams local and expose captures and summaries on demand.

**Still open.** Review [scope, permissions and recovery policy](../../open-questions/tooling/shared-session.md).
Keep [experimental preview delivery](session-design.md#control-and-preview-data) separate from command transport.

[Read the comparative subsystem research](../../research/subsystems/tools/control.md)

[Sound design workspace and agent workflows](sound-design/README.md)
