# Price the entire motion path on Apple Silicon

[Tests](fixtures.md) · [Failure checks](checks.md) · [Performance rules](../../../architecture/performance-design.md)

**Proposed lab screen only. No Ichor timings.** Start with a 16 GB M2
Mac mini, native arm64 release, Metal, fixed 1920 × 1080. Pin OS, build,
adapters, precision, worker count, in-flight limit, display settings and
thermal state. Record CPU-only and native GPU lanes separately. WebGPU
over Metal and CUDA need their own evidence.

## Two fair comparisons

1. **Whole system.** Compare the simple chain, XPBD, framed rods and
   learned variant on identical guide IDs, rest shape, masses, pose,
   gust, timestep, substeps, colliders, required contact modes, followers
   and rendering. Sweep iterations to equal [quality](checks.md). Include
   a matched-work comparison. Mark missing twist or pair contact unsupported
   on that case. Never remove a requirement to make two bars comparable.
2. **Isolate the update.** Compare a classical optimizer and a NeDO-style
   proposal on the same implicit objective, gradients, degrees of freedom,
   initial state, pinning, contact detection and truncation. Use identical
   pairs on frozen one-step inputs. In full rollouts regenerate contacts
   from each trajectory under the same policy. Include history, inference,
   safety checks and recovery. Pin weights, license, precision, training
   split and unseen grooms and clips. Report training separately.

## What to record

Run 30 seeded, order-randomized pairs per case in fresh processes. Warm
a disposable copy for two seconds and restore the common start. Separate
cold load, first use and warmed traces. Run unpaced with one tick per
frame and repeat paced at 60 Hz. Keep raw frame IDs and samples.

- Time root skinning, pose and proxy preparation, candidate search, solve,
  follower reconstruction, upload, extraction, rendering, GPU completion,
  readback and waits. Record overlapping intervals on calibrated clocks.
  Report end-to-end frame intervals and input-to-visible delay separately.
- Report p50/p95/p99, worst tick and worst frame across runs. Tag turns,
  contacts, resets and switches through the last dependent fence or
  cleanup. Give the worst absolute frame and largest matched increase
  versus a no-switch trace. Count missed presents and deferred promotions.
- Track peak allocated and resident bytes, histories, scratch, weights,
  collision grids and old/new buffers. Avoid double-counting shared
  allocations. Repeat load, switch and unload to check reclamation.

## What would change the choice?

For A–C and the planned 32-character mix, propose median run p95 ≤16.67 ms
for the whole frame, worst warmed event frame ≤25 ms and switch spike
≤4 ms above control. Start with 64 MiB for one character and 256 MiB for
the crowd in incremental hair allocations. Report cold maxima separately.
Test overload and the large-guide sweep for safe degradation and limit
discovery. None of these numbers is a product commitment.

Prefer a cheaper chain where it passes. Promote rods where they uniquely
preserve twist or curl. Promote learned updates only after held-out cases
pass with no extra failures and the paired 95% bootstrap interval for
median whole-frame p95 difference lies below zero versus the best passing
conventional path. A faster forward pass alone changes no choice.

[Next · Sequence the evidence](../../../../PROGRESS/hair-motion.md)
