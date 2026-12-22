# A · Controlled arrivals and seam captures

[Crossing](crossing.md) · [Reference policy](fixtures.md)

**Synthetic schedule.** In both directions use the controller's cell and
eight neighbours. For prediction add a column three cells tall just
beyond the leading edge. Prewarm the initial set. Update demand after
each step and reverse the lead after tick 300. In this run a requested
column supplies coarse coverage after four ticks, required gameplay
data after twelve and full detail after eighteen. Release idle columns
after four ticks. Reserve 8 MiB per cell including preparation, with
16 slots. The crossing fault delays only the required gameplay data
for column 0. Keep visual responses unchanged to expose false readiness.

## Capture recipe

Pin assets, pivots, texture borders, visibility masks, resolution
1920 × 1080, linear color, bilinear filtering, no jitter or temporal
reconstruction. Draw an exhaustive resident reference with matching
per-cell levels, then compare against the fine source.

- **2D.** Centre the camera on (player X, 2). Use 16 then 32 pixels per
  metre. Centre tile artwork in each tile. Anchor a canopy sprite at
  every boundary with a bottom-centre pivot. Compare the ordered sprite
  IDs, light mask and painted contours while the backdrop moves.
- **3D.** From (player X − 4, 1.25, 8) aim at (player X + 8, 0, 8)
  with vertical field of view 50° and 40 m far plane. Mirror the X
  offsets on reverse. Use a contrasting background behind joined terrain.
  Exercise every corner with downcasts 1 cm either side of each edge.

Compare corresponding projected contours in both directions. Fail if
either maximum nearest-edge distance exceeds 1 output pixel, any
expected solid sample sees background or an edge disappears. Run
collision sweeps and path queries with presentation off as well. An
overlapping draw cannot repair a missing contact.

[Next · Redirect a trip](teleport.md)
