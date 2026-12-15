# What the learned update can replace

[Comparison](README.md) · [Original NeDO paper review and Newton experiment](../neural/nedo.md)

**Research only.** The original [NeDO solver](https://github.com/zhojyu/nedo/blob/7fdfb8c074/nedo/solver/solver.py#L207-L266)
feeds an explicit energy gradient, pins, graph and history into a learned
iteration. It constrains the proposal and can [truncate displacement against detected contacts](https://github.com/zhojyu/nedo/blob/7fdfb8c074/nedo/solver/solver.py#L120-L128).
Cloth and solid results do not establish torsional hair motion. Keep
collision, boundary conditions, integration and error checks explicit.

## tinyNeDO's WebGPU rod preset

Rechecked [the earlier revision](https://github.com/wrong-nebula/tinyNeDO/blob/f75915d/demo.js#L492-L506)
and `4add69b0a58`. The distinction between attachment, obstacle contact
and strand contact changes the comparison.

- The [README table](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/README.md#L37-L41)
  advertises 96 × 16 at 59.9 FPS. The [builder](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/demo.js#L492-L587)
  allocates **96 × 20** nodes. It emits graph edges, bend triples and
  draw indices for ribbons. The [simulation face list](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/demo.js#L156-L166)
  starts empty and the ribbon indices never enter it.
- [Rotating pin targets](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/demo.js#L2076-L2095)
  attach roots to a sphere. [Sphere and floor parameters](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/demo.js#L2103-L2133)
  feed [per-vertex contact and friction](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/shaders/physics_grad.wgsl#L288-L325).
  The preset sends zero capsules to the truncation pass. This provides
  no swept strand versus moving shoulder or clothing result.
- The same rod flag disables edge–edge tests. With [zero mesh faces](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/demo.js#L621-L644),
  the [step sequence](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/step_sequence.js#L130-L165)
  also skips vertex–triangle contact gradients. Neither route demonstrates
  rod–rod or same-strand self-contact.
- The [active hook](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/demo.js#L2221-L2255)
  inserts [stretch, wind and curvature gradients](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/shaders/rod_grad.wgsl#L58-L108).
  The bend term penalizes a tangent difference relative to zero. No
  authored rest curl, material directors or twist update is visible there.

The project's [native conformance rules](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/conformance/README.md#L73-L88)
allow missing self-contact trajectories on Metal and CUDA. On one
[reported M1 cloth grid](https://github.com/wrong-nebula/tinyNeDO/blob/4add69b0a58/native/metal/metal_benchmark.json#L1-L9),
the forward pass improved from 0.251 to 0.232 ms while the step grew
from 4.97 to 5.66 ms. These are author measurements for cloth. No timing
was independently reproduced.

[Next · Compare equivalent motion and contact](costs.md)
