# Candidate hardware and ordinary workloads

[Audit](audit.md) · [Combined scene](combined.md) · [How to measure](measurement.md)

**Proposed trials, unmeasured.** Use the same 1920 × 1080 output,
render scale 1, fixed AA, 60 Hz presentation and 60 ticks/s on all
three. These machines sample different constraints. None establishes
a minimum specification.

| Lab configuration to request | Why include it | Trial peak live backing |
| --- | --- | ---: |
| M1 MacBook Air, 7 GPU cores, 8 GB, native arm64 | Lower-end Apple Silicon, shared memory and sustained thermal pressure | 3 GiB |
| M2 Mac mini, 16 GB, native arm64 | Compare with the existing [surface trials](costs.md) | 5 GiB |
| Ryzen 5 5600, 16 GB, desktop RTX 4060 8 GB, Windows x64 | Discrete transfers, local memory pressure and independent queues | 6 GiB total, including at most 4 GiB local GPU |

Reserve space for the OS and other users of memory. Check the actual
SKU, available headroom and [counter support](../character-shading/devices.md)
before a run. Treat Metal and D3D12 as candidates. An unsupported
configuration narrows the claim. Test lower resolution in a separate
record.

## Two ordinary traces

For each [reference genre](../../decisions-made/game-targets.md) play
600 ticks with input, collision, audio, UI and live simulation. Freeze
content hashes, seeds, paths, animation, visible counts and camera tracks.

- **Native 2D room.** Four 64 × 64 tile chunks, three painted layers,
  128 animated sprites, 32 moving bodies, eight local lights and 1,024
  motes. Pan across a seam, open the lit door, collect an item and
  return. Check tile order, pickup count and the blocker silhouette.
- **Third-person 3D.** Four 64 m cells, 2,000 prop instances, 16 animated
  characters, 32 moving bodies, sun and four local lights. Follow the
  character past a reflecting quay, turn to reveal the gate and return.
  Check the permitted reflection, contact and route.

Pin visible coverage at landmarks independently of submitted counts.
A hidden or omitted workload cannot win.

[Next · Compete for one frame](combined.md)
