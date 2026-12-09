# Networking

Networking is a first-class, optional engine service for general-purpose 2D and 3D games. Keep sessions, transport, game commands, replication, authority, prediction/interpolation, visibility and diagnostics composable; support client/server and peer-hosted models without forcing one topology on every game.

Keep game semantics above transport. Games explicitly declare replicated data, authority and validation rules. Use versioned schemas, frame-stamped input, and distinct delivery policies for control messages and replaceable high-rate snapshots. Network simulation and packet processing stay inside runtime systems; tools can inspect and control test sessions through the typed agent API without per-frame RPC.

The full comparison of architectures, reusable implementations, dependencies, performance/portability constraints and Blood release gates is in [networking research](../../research/subsystems/simulation/networking.md).

**Dependencies:** stable entity identity, fixed ticks, schedulable/replayable systems, physics and transform ownership, versioned serialization, content hashes and headless runtime.

**Open decisions:** recommended topology/profile; engine versus adapter ownership of auth, matchmaking and hosting; target transport capabilities; rollback boundary; schema migration; and declared cross-platform determinism guarantees. Defer transport selection and determinism promises until Blood's socket, threading, serialization and target capabilities are known.
