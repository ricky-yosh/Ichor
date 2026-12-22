# Follow a change from source to a saved game

**Proposed comparisons · unverified.** Use the [reference games](../game-development-workflows.md#representative-profile-fixtures-proposed-registrations).
An editor can repeat the authoring checks later. Each starts headlessly.

## M4 · Build together

In `game-3d-arena-v1` change the component schema and its collision
importer together through `game-shared-authoring-v1`. Start
from a working build A and generation G1. Compile B from a pinned source
snapshot against the declared bootstrap inputs. Stage its descriptors
and importer privately so a clean cook can build G2. Reject a build graph
where the importer itself needs the product it has yet to produce.

Compare the source digest, executable, operation catalog, schema, importer
and content pin in the CLI and a second authorized client. Fail compilation,
then in a separate run fail the cook. Race activation with a newer reimport.
Require A/G1 to stay usable. A prepared candidate must never change the
running catalog. For this incompatible pair refuse A/G2 and B/G1.
Restart into validated B/G2. Verify the new descriptor and collision
product. An optional [live swap](../runtime/code-workflow.md#development-reload-and-debugging)
needs its own failure run. Compatible content-only reload stays available.

## M4 and M7 · Find every runtime dependency

Declare roots for code, scenes, runtime lookups, seeded variants, fallback
assets and required notices. Include a rare room selected only by a second
seed and an arena material selected only by a permitted fallback. Trace
their dependencies to the actual package. Remove each required product in
turn and require refusal before publication. Reject an unbounded lookup
unless the profile can declare and validate its complete allowed set.

Rebuild with an empty cache and a warm cache. Compare the [same export
tuple](distribution.md) and normalized payloads. Launch both paths from
the package without the project or authoring tools. Check the cold-load
IDs, product hashes and selected variants. Include a private unused take
and a development fixture in the source tree. Neither may ship.

## M7 and M8 · Update without losing progress

Pin the [save policy](../game-development-workflows.md#product-capabilities-surfaced-by-the-traces)
before the run. Give the room a collected key and the arena a durable
unlocked route. M7 checks the installation and user-data disposition.
M8 checks what the player can actually do after conversion.

1. Preserve save A. Migrate a copy, interrupt before commit, then
   repeat successfully. Reopen B, use the unlocked route or key once
   and save new progress B. Check references and absence of duplicates.
2. Return to A under the declared rollback policy. Open a compatible
   copy or refuse safely. Never infer a reverse migration. Keep B's
   progress recoverable. Retry B and require the newer progress.
3. Remove a required migration and try an ambiguous ID remap. Show
   the affected reference, preserve both originals and offer recovery.
   A replay of A still needs A's pinned inputs.

[Export checks](distribution.md#export-contracts) ·
[Qualification](qualification-design.md#future-contract-tests)
