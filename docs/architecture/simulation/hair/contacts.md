# What can pass through what?

[Hair motion](README.md) · [Failure checks](../../../research/physics/hair/checks.md)

**Proposal.** Specify physical thickness, contact masks, friction and
required interactions per group. Distinguish an intentional tie from a
collision. An occluded contact can still determine where a visible end
emerges.

## Body, clothing and followers

- Start with moving head, neck and shoulder spheres or capsules. Sweep
  finite-radius **segments** against moving proxies. Test both endpoints
  and interiors. Subdivide fast relative motion or use continuous tests
  with conservative candidate bounds. Pinning the root explains only
  its attachment.
- Compare a skinned surface or a narrow signed distance field where a
  convex proxy bridges gaps, misses an ear or floats above the shoulder.
  Measure refit, field resolution, sign errors on thin layers and latency.
  Give an open collar an explicit sided surface and thickness.
- For one-way clothing contact, publish the deformed collar at a named
  barrier before the hair step. Use matching time samples. On a missing
  update, use an approved swept envelope or report degraded contact.
  Never treat a stale mesh as current. Bidirectional cloth forces require
  a shared solve or a bounded exchange with measured reaction lag.
- Solve normal separation and tangential sliding against relative surface
  motion. Validate reconstructed followers against an independent surface.
  Compare inflated lock envelopes with limited follower correction. If a
  follower keeps clipping, refine its guide set. A visibly floating lock
  is also a failure.

## When hair should collide with hair

| Need | First method | When to pay more |
| --- | --- | --- |
| Short tips, sparse fringe | Root shape and body contact | Add separation if independent locks visibly merge. |
| Dense loose hair | Coarse density, pressure and velocity transfer to retain volume | Use selected guide pairs if opposing locks tunnel through each other. Volume can look right after a crossing. |
| Tight curls and long loops | Include nonadjacent segments of the same guide | Add swept self-contact when folding or inversion persists. Track contact and sliding over time. |
| Braids and ties | Drive a bound bundle with material frames, authored crossovers and sliding limits | For separating or unraveling locks, test inter-guide friction and explicit crossing constraints. A rigid weave cannot demonstrate unbraiding. |

Build candidate pairs in a spatial grid or hierarchy, excluding immediate
neighbors and declared attachments. Keep a single pair owner across groups.
Count candidate overflow and cap hits. Retry, use a declared conservative
fallback or fail the required case. Never drop mandatory contacts silently.

[Next · Preserve motion as detail changes](continuity.md)
