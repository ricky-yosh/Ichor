# Asset pipeline

Ichor needs a unified 2D/3D asset lifecycle: stable project identity, typed importers, dependency tracking, deterministic versioned derived data, runtime handles, and cooked distribution. Development supports inspection/reimport and optional hot reload; shipping loads cooked content without the source tree.

**Direction:** one logical loading contract over file-backed development sources and packaged runtime data. Import, inspect, validate, and build operations must be available headlessly through CLI/RPC and reflected in synchronized GUI state.

**Open:** file-centric metadata versus catalog/database; streaming and eviction policy by platform; codecs/interchange and remote content/mod support. Blood's filesystem, async, FFI, and target support gate concrete libraries.

[Detailed research, alternatives, dependencies, and agent test cases](../../research/subsystems/content/assets.md) · [Distribution](distribution.md) · [Serialization](../runtime/serialization.md)
