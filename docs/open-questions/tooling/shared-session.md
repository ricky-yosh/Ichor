# How do a person and an agent edit one running session?

**First design exercise.** An agent reads a light’s brightness. A person adjusts it in the GUI. The agent then submits an edit based on its earlier read. Sketch what each client sends and what each user sees.

| Question | Candidate to evaluate |
| --- | --- |
| How does the agent find the light and learn what it can change? | Expose stable object IDs, available operations, and machine-readable parameter descriptions. Give the CLI a JSON output mode. |
| How does the backend handle the stale edit? | Return an object revision on read. Accept an edit against that revision or return a structured conflict so the client can reread. |
| How does the GUI see an accepted CLI edit? | Publish a change with the new revision. Allow a reconnecting client to read current state. |
| Which rules can a debug session bypass? | Have the backend enable named development operations. A teleport can bypass movement rules while still requiring a valid object and destination. |

**Done when** the example covers success, conflict, and reconnect, and both clients can explain the final value. Transport and Blood bindings can be evaluated separately. [Shared engine control decision](../../decisions-made/engine-control.md)
