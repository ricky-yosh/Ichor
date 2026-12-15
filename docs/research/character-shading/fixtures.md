# Replay the same character

[Evidence](README.md) · [Visual checks](checks.md) · [Device costs](costs.md)

**Proposed, unregistered.** Freeze the [source kit and portrait rig](inputs.md).
Use [hair motion traces](../physics/hair/fixtures.md) over ticks 0–599 at
60 Hz, seed `0x1C40_2026`. Replay identical settled poses, guide samples
and skin deformation per pair. Pin exposure, white balance, jitter and
render scale. Disable motion blur and depth of field. Repeat finalists
with the intended post-processing stack.

## Four shots

1. **Dialogue.** Hold the camera. Keep the key at 0° through tick
   30, sweep to 90° at 180, hold through 210, reach 180° at 360 and
   hold. Use smoothstep. Repeat with a narrow key, then a warm environment.
   Compare dark, pale and dyed grooms, sparse bangs and dense curls.
   Keep the face, moving hair and reflective metal armor **in one frame**
   under the same key and environment. Lock exposure, white balance and
   tone curve for the entire sweep across both paths in each comparison
   (for example, cards versus strands). Track the part, temples, pale
   interior, cheek, freckles, forehead highlight, fringe shadow and
   [reflection crossing the plate](checks.md#dialogue-under-one-light).
   Replay a pinned guide trace over a marked plate patch. Show it clear
   at 60, covered by the lock at 90 and clear again at 120.
2. **Transmission and crop.** Repeat with at least six characterized
   skin reflectances spanning lightness and undertone on identical geometry.
   Vary only reflectance first, then use individually fitted materials.
   Hold the key at 180°. Cover the entire light as seen from the marked
   ear with an opaque flag at ticks 180–299. Compare a thick neck.
   Pass a finger over the cheek at 60–120. Use a lens shift over
   360–480 to move the ear through the frame edge and return by 599.
   Repeat with overscan cropped to identical rays and pixel scale.
3. **Moving edge.** Replay [A's turn and fringe](../physics/hair/fixtures.md#a-turn-snap-and-settle)
   over black and white backgrounds. Pan 0.25 output pixels per tick
   over 60–120. From tick 69 replay [C's branches](../physics/hair/fixtures.md#c-same-instant-different-discontinuities)
   at 70 with fixed detail and a second uninterrupted view. Separately
   cross two locks, force visibility overflow and remove temporal support.
4. **Crowd.** Use [D's 32 actors and 90-tick exchanges](../physics/hair/fixtures.md#d-promote-a-crowd).
   Hold guide detail fixed while switching shading and representation
   independently. Then run integrated changes, simultaneous promotion
   requests, two views and a return to the initial distance. Record
   actual choices.

For each shot vary one factor, then pair the complete cheaper and richer
paths. Fix camera, lighting, source identities and output dimensions within
a pair. Compare alternative cooks from the same source at matched framing.

[Next · Establish references and failure limits](checks.md)
