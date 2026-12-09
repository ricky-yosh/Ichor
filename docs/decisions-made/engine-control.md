# Share one JSON-RPC interface across engine tools

**Direction agreed December 7, 2026.** The engine backend owns the running session. The CLI and GUI operate on that session through a common discoverable, typed JSON-RPC contract and synchronize their views with backend state. Creating, inspecting, editing, testing, and debugging games must work without operating the GUI. An agent can use the CLI to inspect or edit the same scene a person has open in the GUI.

The separate development-only debug CLI also connects to the backend. During development it can dump state, manipulate the running engine, and bypass specific rules. An example would be moving a character past a locked door to reproduce a bug.

**Runtime boundary.** Expose developer operations such as inspecting a scene, editing an object, pausing, and stepping. Keep per-frame physics, drawing, and audio inside the runtime. This lets tools control an engine running without a GUI while preserving direct calls in timing-sensitive code.

JSON-RPC 2.0 describes request and response messages and leaves the transport open. Session discovery, change delivery, and debug capabilities need their own design. [Protocol specification](https://www.jsonrpc.org/specification) · [Shared-session design questions](../open-questions/tooling/shared-session.md)
