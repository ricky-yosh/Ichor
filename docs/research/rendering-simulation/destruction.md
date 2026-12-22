# What should survive a break?

[Research index](README.md) · [Proposed architecture](../../architecture/simulation/destruction/README.md) · [Three scenes](destruction-scenes.md) · [Apple Silicon checks](destruction-costs.md)

**Recommendation, unverified.** Give the game one inspectable account of
what broke, why, and what still blocks movement. Start with cooked clusters
and progressive bonds. Let runtime geometry and structural models change
that same state. A cut can create new pieces without releasing them. Loss
of support can move an entire assembly without creating any geometry.

## Which approach earns its cost?

| Method | Use it for | Limit and discriminating test |
| --- | --- | --- |
| Intact/cracked/broken swaps | Cheap, scripted openings with known collision | Few silhouettes. Can the wall take a second cut in an unplanned place? |
| Artist-authored hierarchy and support graph | Local failures, nested clusters, reproducible low-cost collision | More cooking and storage. A graph search misses an overloaded surviving column. Test the gallery with two loads. |
| Precomputed modes plus impact projection | More variety on a known solid without solving a new crack path from scratch | Precomputation, representation limits and new collision work. Compare repeated impacts against authored patterns and live cuts. |
| Live polygon or solid cutting | Player-shaped openings and repeated edits | Topology repair, proxy generation, save size and impact stalls. Try grazing and off-seam cuts, then reload. |
| Load rules, bond stress or deformable solids | Failure beyond the directly hit region | Increasing state, calibration and coupling costs. Compare load redistribution and first failure against an independent frame model. |
| Individual rubble bodies or compacted groups | Persistent cover, obstacles and later interaction | Active pairs versus proxy error. Clear one overlapping blocker, wake the other and compare passage after streaming. |

[Primary evidence](destruction-evidence.md) separates released games, engine
interfaces and experimental source. No evidence here qualifies a backend,
an Apple target or a deterministic profile.

## What would change the recommendation?

Prefer simple swaps for profiles whose full interaction set they reproduce.
Move live cuts ahead of cooked assets where off-seam play matters and
repeated cuts meet the [impact and restore checks](destruction-costs.md).
Promote a stress model if it predicts held-out failures that graph rules
miss within budget. Prefer individual bodies if compacting rubble changes
a required interaction. A richer backend can own more computation if an
adapter can still export, restore and explain the same outcomes headlessly.

[Next · Compare the evidence](destruction-evidence.md) · [Sequence the work](../../../PROGRESS/destruction.md)
