# Visibility and geometry evidence

[Shipping target](../../architecture/presentation/geometry/README.md) · [Rendering research](../subsystems/presentation/rendering.md) · [Progress](../../../PROGRESS/geometry.md)

**Recommendation for review.** Keep a portable conventional path that
could ship by itself. Spend additional work only where a matched scene
shows which cost dominates. All Ichor results are unmeasured.

| Decision | First comparison | Evidence that would change it |
| --- | --- | --- |
| Adopt [per-view bounds and frusta](visibility.md) | Flat scan against indexed cells with identical batches | Keep a scan on small or rapidly changing sets if maintaining the index outweighs skipped work. |
| Prototype selective occlusion | CPU walls and current-frame depth in the [street](street.md), terrain horizon on the [ridge](ridge.md) | Enable per workload only with correct reveals and lower total time after all passes. |
| Adopt [authored and generated levels](lod.md) | Bounded instancing against individual draws and distant proxies | Switch to impostors only where coverage, lighting, turn stability and memory pass. |
| Prototype [resident clusters](virtual.md) for rigid detail | Compare with the best compliant partitioned meshes in the [flight](flight.md) | Expand if equal quality costs less or finer silhouettes fit the same budget. |
| Defer paging, specialized raster and deformation | Add each independently under [device limits](devices.md) | Paging must solve a measured residency limit and survive misses. Each extra path must beat its own simpler control. |

Released engine code establishes available mechanisms. A named game
establishes use for its content. Papers and vendor samples explain
algorithms. None establishes an Ichor frame time or Blood binding.

[Next · Evidence by stage](visibility.md) · [Run the three comparisons](fixtures.md)
