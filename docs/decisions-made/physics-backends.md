# Game code targets Ichor’s physics API

**Direction agreed December 8, 2026.** A project should be able to change its physics backend through configuration and rebuild or restart, keeping game code that uses the supported Ichor contract. Ichor owns world and body handles, units, command timing, query results, and errors. Each adapter translates those operations into its solver’s API.

| Part of the boundary | What developers and tools can rely on |
| --- | --- |
| Capability negotiation | A project declares required and optional capabilities. The backend reports supported dimensions, shapes, joints, queries, and replay guarantees. Before simulation starts, the backend reports unmet requirements to the CLI and GUI. An optional feature may use a fallback the project explicitly chose. |
| Common contract tests | Run the same game fixture through each adapter. Check that a filtered ray hits the intended body, a destroyed handle is rejected, and a contact event becomes visible at the documented tick boundary. Test declared capabilities separately and allow stated numerical tolerances. |
| Backend-specific extensions | Expose additional features through a discoverable, namespaced extension with a version and typed operations. A project using one declares that requirement. Its portability depends on another adapter providing compatible semantics or the project supplying an alternative. |

**Meaning of a swap.** A fresh world can be built from portable scene descriptions. Contact order, resting poses, trajectories, and tuning may differ across solvers within the contract. Live migration and cross-backend checkpoint or replay compatibility each require a separate design and validation. Pin the backend and version when exact replay matters.

Backend choices, capability vocabulary, and Blood binding details remain open. [Physics evaluation guide](../research/physics/README.md)
