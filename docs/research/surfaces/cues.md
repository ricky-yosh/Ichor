# When an effect carries a game rule

[Audit](audit.md) · [Observer permissions](../../architecture/simulation/weather.md) · [Readability](readability.md)

**Proposed decision.** Remove the effect. If a permitted player loses
information needed to act in time, protect that information independently
of the emitter. A game declares meaning, audience, region, start and
end ticks, required action and minimum substitute.

| Example | What survives pressure |
| --- | --- |
| Ambient spray, dust flecks, trailing sparks | Reduce density or drop first. Record IDs, counts and cause. |
| A burst indicating which pad will flood | Keep the hazardous side and warning interval. Swap the rich pattern for a high-contrast outlined X and hatching on that pad. |
| Flood damage, a blocking cloud or a route closure | The game owns contact, perception and passage. Draw the permitted consequences. Particle count, sorting and depth collisions have no authority. |

Reserve an independent draw and resident fallback material before
admitting the scene. Suppress optional decoration that would obscure
the sign. Preserve depth and [layer order](../../architecture/presentation/geometry/visibility.md).
If required cues cannot coexist, reject that configuration before play.

## Force the fallback

In a native tile room and on a 3D apron put two adjacent pads in full
view. At tick 80 fill a 1,024-slot cosmetic pool with long-lived motes.
At 90 request 128 warning particles and 256 extra sparks. Admit none.
Require the substitute immediately and report both refusals. At 120
request dust IDs 1–512 in order. Expect 512 refusals. For partial
admission expire 256 motes at 120 just before **dust**. Require IDs
1–256 admitted, 257–512 refused. Price all requests, including drops.

A single event H marks one pad on ticks 90–149. At 150 flood that pad
once. Station a probe on each and require one affected probe, the
correct side and no second hit. Mirror the trace. Repeat with a
2,048-slot control that admits all requests. Separately disable all
optional effects. Test CPU and GPU paths and switch each way at 105.
Replay from 89 and seek into 110. Require one current cue without
resetting its clock, replaying the burst or duplicating hits.
Compare [headless outcomes](../../architecture/simulation/integration-workflow.md)
for each matching input trace.

[Why test capacity](evidence.md) · [Next · Check the player view](readability.md)
