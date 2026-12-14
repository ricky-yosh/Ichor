# Coverage audit

**Architecture baseline: 1d82dd3. Tracking revision: this checkout.**
The earlier audit's 205 owner checks plus 18 end-to-end additions gave
the original 223. The [matrix](matrix.md) adds two proposed
[local diagnostics checks](../docs/architecture/tooling/copy-diagnostics.md#acceptance). Counts in older audit documents refer to
their historical snapshots, not extra current contracts.

Five independent domain audits (runtime, presentation, delivery, gates and
traceability), followed by two independent reviews of the revised tracking
structure, established the following documentation coverage:

| Inventory | Count | Evidence |
| --- | ---: | --- |
| Canonical acceptance IDs | 225 | Exact owner leaves; definition digest in matrix |
| Non-counting capability groupings | 31 | Registry |
| Additional scoped candidates | 45 | 39 scope-review and 6 profile-evidence candidates |
| Accepted direction decisions | 4 | Canonical decision index |
| Architecture decision queue items | 13 | P0/P1/P2 |
| Blood qualification probes | 8 | B-01–08 |
| Target qualification levels | 5 | Q0–Q4 |
| Subsystem dependency relationships | 16 | Canonical dependency table |
| Milestone candidates | 9 | M0–M8 |
| Engine implementation or verification claims supported | 0 | No registered manifests, implementation or run records |

The audits located breadth gaps in physics feature conformance, input mapping,
animation graphs, audio mixing/streaming, networking, player UI and text,
rendering/AA, scripting, tool surface exposure, content custody/variants,
platform coverage, budgets, navigation, procedural worlds and release policy.
The registry now exposes these separately rather than treating boundary tests
as comprehensive feature support. The candidate set is a review inventory,
not a claim of complete approved product scope. Cross-owner integration
relations in the gate index are illustrative; the exact source references
remain in the end-to-end owner tables.

Research/design artifacts exist, but they do not establish implementation
feasibility. The [reference games](../docs/decisions-made/game-targets.md) are agreed.
Choose the [first scene](../docs/open-questions/scope/first-game.md) and
target/device, then review identity, execution, authoring authority,
source/build and content policies. Gate manifests remain unapproved. Resolve transport, schema,
compatibility, physics units/tolerance, replay, optional service profiles,
render history/quality, asset provenance, save/update policy and measurable
workload budgets. No library or adapter is selected.

Blood is the critical external blocker: B-01 needs a real compiler, runtime and
repeatable build on the first target. B-02 ownership, B-03 native ABI, B-04
concurrency, B-05 schemas, B-06 modules, B-07 host services and B-08
numeric/timing/profiling remain incomplete. Use claim-scoped prerequisites;
do not infer support from candidate research. No Q-level or milestone is
qualified. The next defensible evidence is a pinned B-01 run and reviewed
profile/fixture manifest, not a subjective progress percentage.

Reproduce the audit inventory using `python PROGRESS/tools/render.py --check`.
This checks documentation routing and consistency only, not engine behavior.
