# Authoring and debugging a shared engine session

**Agreed direction.** The backend owns session state. The CLI offers the full development workflow headlessly, the GUI presents that state visually, and a separate development-only debug CLI exposes explicit diagnostic overrides. Performance-critical engine calls stay inside the runtime. [Engine control decision](../../decisions-made/engine-control.md)

| Workflow | Proposed observable result |
| --- | --- |
| Create | Create a project, register a game system, import a scene, and place an object. Return IDs, build diagnostics, and changed files. |
| Inspect and edit | Discover available operations and types, query selected fields, apply an edit, and see its revision arrive in the GUI. |
| Test | Start an isolated session, supply input, advance controlled time, and assert on state or captured output. Return failures as data. |
| Debug | Pause at a tick, dump selected state, apply a named override, step, and compare observations. Include the override in the session trace. |

[Reactive canvas GUI proposal](reactive-canvas.md) · [Agent-native interface proposal](agent-interface.md) · [Shared-session protocol and transaction deep dive](session-design.md) · [Verification and replay deep dive](verification-design.md)

[Thin frontend integration and native viewport](frontend-integration.md)

**Protocol design to evaluate.** Describe parameter, result, and error schemas once and expose the available methods at runtime. OpenRPC provides a discoverable schema format. Bevy Remote demonstrates world queries, mutation, and reflection over JSON-RPC. Compare schema generation from registered operations with maintaining an explicit versioned contract before choosing tooling. [OpenRPC](https://open-rpc.org/) · [Bevy Remote](https://docs.rs/bevy/latest/bevy/remote/index.html)

**Build boundary.** See [disposable Debug setup](agent-debug.md#disposable-test-setup)
and [release rejection](session-design.md#release-rejection). The ordinary
CLI can offer [Copy Diagnostics](copy-diagnostics.md) without Debug.
[Compare the options and evidence](../../research/debug-and-diagnostics.md).
Keep render buffers and audio streams local and expose captures and summaries on demand.

**Open design questions.** Which edits affect project files, which affect a play session, and when can a developer deliberately copy changes between them? How should clients resume after a missed event or retry an edit after a lost response? [Shared-session design exercise](../../open-questions/tooling/shared-session.md)

[Read the comparative subsystem research](../../research/subsystems/tools/control.md)

[Sound design workspace and agent workflows](sound-design/README.md)
