# What do we know about Blood?

The [project README](../../README.md) names Blood as the intended language for Ichor and its games. The project brief describes Blood as unreleased. We have no specification or toolchain details in this repository.

| Evidence to collect | Decision it would inform |
| --- | --- |
| Supported compiler targets and a working build | Which runtimes, editors, and headless tools can ship on each target |
| A documented platform API or working library call | How input and rendering reach the device |
| Documented lifetime and cleanup behavior | How engine resources are released |
| Foreign-call ABI, data layout, callback rules, and linker support | Whether a candidate library can be integrated and packaged reliably |
| Tasks, threads, and synchronization primitives | Which scheduler and audio callback designs are viable |
| Type metadata, code generation, and module support | How components and plugins publish schemas and register operations |

When evidence arrives, add its source, version or date, and what it establishes. [First platform experiment](../open-questions/tooling/platform-access.md)
