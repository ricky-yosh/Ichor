# Simulation and device services

These services consume scheduled world data and device events. Each exposes commands and diagnostics to development tools.

| Capability | Scope |
| --- | --- |
| [Physics](physics.md) | Bodies, queries, contacts, fixed ticks, and transform ownership |
| [Character Control](physics.md#character-control) | Movement intent and pose authority, including optional per-character [learned trials](../../research/physics/locomotion/README.md) |
| [Destruction proposal](destruction/README.md) | Progressive damage, changing geometry, structural support and persistent rubble in 2D and 3D |
| [3D hair motion proposal](hair/README.md) | Scalp binding, guide motion, contact, recovery and crowd transitions |
| [Weather and visibility](weather.md) | Fixed-tick weather and observer rules across presentation settings |
| [Water rules](water.md) | Wet boundaries, currents, swimming and buoyancy at the fixed tick |
| [Audio](audio.md) | Buses, streaming, spatial sound, and the device callback |
| [Input](input.md) | Raw events, action mapping, rebinding, and replay |
| [Networking](networking.md) | Transport, authority, replication, prediction, and reconciliation |

[Runtime service integration workflow](integration-workflow.md)

**Integration question.** A network correction may rewind a simulation tick. Decide which inputs and physics state must be reproducible and which presentation effects can be regenerated.
