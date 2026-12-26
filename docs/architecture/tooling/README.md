# Authoring and debugging a shared engine session

**Agreed direction.** The Blood backend owns session state. Use the
[regular CLI](agent-interface.md) for headless development and the separate
development-only [Debug CLI](agent-debug.md) for privileged controls.
Establish the headless path first. The [Rune editor](../../../editor/README.md)
joins the same session. Performance-critical calls stay inside the runtime.
[Engine control decision](../../decisions-made/engine-control.md)

| Workflow | Proposed observable result |
| --- | --- |
| Create | Create a project, register a game system, import a scene, and place an object. Return IDs, build diagnostics, and changed files. |
| Inspect and edit | Query selected fields, commit, inspect, undo and redo through the backend. Check [live feedback](canvas-events.md#showing-an-accepted-edit) in the editor at M6. |
| [Point & Tell](point-and-tell.md) | Review and correct a scene or replay reference attached to speech or text. |
| [Play before committing](playable-previews.md) | Try the edit privately and explicitly accept or discard it. |
| [Author game assets](authoring/README.md) | Sculpt ground, edit meshes and sprites, paint surfaces or sequence shots. Resume unfinished work and compare the publication with play. |
| [Compose music](music-authoring.md) | Revise an editable piece and hear the chosen version in play. |
| Test | Start an isolated session, supply input, advance controlled time, and assert on state or captured output. Return failures as data. |
| Debug CLI | Pause at a tick, inspect authorized state, apply a named override, step, and compare observations. Include the override in the session trace. |

Check [session transactions](session-design.md) and [replay](verification-design.md)
headlessly. [Choose a test](verification-design.md#choosing-a-test) and
follow the [two-client edit fixture](scene-edit-verification.md) for M3.
The [reactive canvas](reactive-canvas.md) adds a client at
[M6](../../../PROGRESS/milestones.md#dependency-dag).

[Native viewport and UI foundation](frontend-integration.md) · [Workspace rules](canvas-layout.md) · [Window and Inspector checks](workspace-witnesses.md) · [Current source paths](../../design/audit/README.md)

**Protocol design to evaluate.** Describe parameter, result, and error schemas once and expose the available methods at runtime. OpenRPC provides a discoverable schema format. Bevy Remote demonstrates world queries, mutation, and reflection over JSON-RPC. Compare schema generation from registered operations with maintaining an explicit versioned contract before choosing tooling. [OpenRPC](https://open-rpc.org/) · [Bevy Remote](https://docs.rs/bevy/latest/bevy/remote/index.html)

**Build boundary.** See [disposable Debug setup](agent-debug.md#disposable-test-setup)
and [release rejection](session-design.md#release-rejection). The ordinary
CLI and Rune use [support reports](copy-diagnostics.md) without Debug.
[Compare the options and evidence](../../research/debug-and-diagnostics.md).
Keep render buffers and audio streams local and expose captures and summaries on demand.

**Still open.** Review [scope, permissions and recovery policy](../../open-questions/tooling/shared-session.md).
Keep [experimental preview delivery](session-design.md#control-and-preview-data) separate from command transport.

[Read the comparative subsystem research](../../research/subsystems/tools/control.md)

[Sound design workspace and agent workflows](sound-design/README.md)
