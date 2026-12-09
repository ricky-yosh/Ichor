# Input

Ichor separates platform device events, normalized controls, action maps, and the timestamped input frame consumed by each simulation tick. Games use named actions while tools can inspect raw events and physical state. Input maps are serialized project/user data; replay and tests can inject recorded frames at the simulation boundary.

The device provider remains replaceable. The engine owns action semantics, lifecycle rules, replay representation, and the agent-facing inspection/injection contract. See the [input subsystem research](../../research/subsystems/devices/input.md) for prior art, candidate tradeoffs, dependencies, Blood gates, and open questions.
