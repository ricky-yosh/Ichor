# C. A moving front over the valley

[Setup](fixtures.md) · [Cloud evidence](clouds.md) · [World field](../../architecture/presentation/atmosphere/clouds.md)

**Proposed, unmeasured.** Reuse [A's terrain and camera](valley.md).
Use a collimated sun at 45° elevation along +Z. Capture incident light
on the ground from above alongside the oblique main view.

## Know where the shadow belongs

First replace the front with a horizontal disk of radius 120 m at
`(−300 + 60t, 1000, 3000)`, where `t` is tick time in seconds.
Transmit 25% of direct sunlight through it. Disable other occluders,
ambient light and view haze. On a flat receiver at height `h` the
shadow center is `(−300 + 60t, h, 2000 + h)`. Repeat at 0 and 100 m.
On relief intersect independent receiver-to-sun rays with the disk.
Pitch the main camera down 20° to lose the disk but keep the shadow.

Use a 1 m ground grid. In the ratio of shadowed to clear direct light
classify samples below 0.625 as shadowed. Compare to the independent
ground mask. On both planes and the relief, including offscreen and
cheap-layer runs, fail centroid error over 2 m, intersection over union
below 0.95, lag over two ticks or mean interior transmission outside
0.25 ±0.03. Exclude a 2 m edge only from the interior mean. The known
disk translation is 1 m per tick.

## Move an authored front

Follow the disk track with a bank in the same light. Take distance
from its center along each axis. Multiply coverage by the three
[tent weights](inputs.md) at those distances divided by half-widths
(450, 200, 450) m and by 0.012/m to get extinction. Use 0.95 albedo
and isotropic scattering. Smoothstep coverage from 0.2 to 0.9 over
ticks 120–360. Cross a weather tile at x = 0 and a shadow-map edge
at x = 150. Compare layers, profile volumes and local voxels.

Integrate density along sun rays for the [reference](scoring.md).
Fail p95 direct transmission error above 0.10 over the projected
bank. The disk formula applies only to the calibration case.
Fly at the moving center's x and z from 700 to 1,300 m over 600
ticks, looking along +Z. Fail seams, phase jumps, stale shadows or
a missing interior on a required traversal.

[Stress the horizon, streaming and rain](weather-stress.md). Record
the [worst switch and streaming frame](costs.md).

[Next · Score the sequence](scoring.md)
