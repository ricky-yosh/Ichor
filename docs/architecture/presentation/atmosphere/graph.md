# From a weather sample to a frame

[Target](README.md) · [Render graph contract](../rendering-design.md#testable-contracts) · [Media composition](media.md)

**Proposed dependencies.** Extract the [permitted scene](../../simulation/weather.md)
and weather at one revision, tick pair and interpolation factor. Lease
all products through the submission fence. Declare reads, writes,
barriers, queue transfers and ownership in the existing graph.

## Light before camera effects

1. **Global air.** Evaluate clear-sky transmittance toward the sun and
   multiple scattering. Cache by physical profile, scale, ground and
   format. Include light parameters when baked into a table. Derive
   direct sun at the surface, sky irradiance and a reflection environment.
   Apply solar attenuation once. Exclude the direct disk from diffuse
   sky lighting when evaluated separately.
2. **Weather and shadow inputs.** Sample [cloud density](clouds.md) and
   light-space transmittance from the same field, sun vector and timestamp.
   Cover offscreen casters. Combine with shadow maps when lighting
   surfaces and media. Update ambient and reflection products for
   changing coverage. Publish complete generations together. Bound and
   expose any refresh lag. A probe cannot recursively read its own update.
3. **Per view.** Build sky radiance and aerial perspective at camera
   altitude and projection. Draw the disk with appropriate angular detail.
   Resolve opaque depth, lit surfaces and velocity. Integrate shadowed
   fog and clouds up to visible endpoints. Use [one transport result](media.md)
   for opaque surfaces, sky and transparency. Reconstruct the scene and
   apply exposure and tone mapping before display-space HUD composition.

## History and recovery

Key temporal history by view, projection, extents, representation and
compatible generations. Reproject stable samples using camera and medium
motion, depth, jitter and exposure. Reject disocclusions, changed lights,
moving shadow boundaries and incompatible density. Never reuse samples
predating a discontinuous source edit or permission change. A camera cut
resets only that view. Teleport, seek or world replacement invalidates all
affected samples. Keep histories private to each eye and probe.

On resize, render-scale or incompatible quality change, reserve overlap,
invalidate affected histories and seed from current data. Retire old
allocations after fences. On pressure or device loss report a coherent
[cheaper path](../../../research/atmosphere/README.md) or unsupported
state. Rebuild from pinned inputs after recovery. Capture the reset
cause, view, effective method, weather time and product generations.

[Next · Handle glass and particles](media.md)
