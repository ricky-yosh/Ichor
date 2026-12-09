# Anti-aliasing and reconstruction

Ichor should expose an AA and reconstruction capability model spanning spatial post-process methods, MSAA, supersampling, temporal AA, configurable render scale, and optional temporal upscaling. No algorithm or third-party dependency is selected.

Treat 3D, pixel-art/2D, smooth vector content, and UI as distinct sampling needs: projects need a crisp pixel-art path and UI composed at display resolution, while 3D cameras may choose quality/performance profiles based on reported device capabilities. Temporal methods require explicit history invalidation, motion-vector/depth conventions, jitter, and capture metadata.

See [anti-aliasing research](../../research/subsystems/presentation/anti-aliasing.md) for technique tradeoffs, reusable implementations, validation cases, platform constraints, and unresolved decisions.
