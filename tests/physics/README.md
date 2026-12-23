# Headless physics fixtures

These operations run an isolated world under the normal Build grant. They
leave the authored scene and the live game untouched. Use a running local
server and its owner grant. The commands below assume a fresh demo project.
For another project use the revision and content generation from its
current session snapshot.

```sh
ICHOR=build/ichor
GRANT=/path/to/session/owner.grant
"$ICHOR" --endpoint "$GRANT" --json physics.inspect \
  '{"project_id":"p-demo","expected_revision":0,"content_generation":"cg-1","fixture_id":"2d-joints-v1"}'
```

Check the selected body and joint, `manifest.scene_hash`, `manifest.backend`
and `observation_sequence`. Use the exact registered impulse for a joint
grid run reaching tick 60. The observation belongs to the initial fixture,
so a fresh run starts at 0. Supply a fresh idempotency key for each distinct
run. Retrying an identical launch with the same key retrieves its receipt.

```sh
"$ICHOR" --endpoint "$GRANT" --json physics.benchmark \
  '{"project_id":"p-demo","expected_revision":0,"content_generation":"cg-1","fixture_id":"2d-joints-v1","expected_observation":0,"idempotency_key":"grid-1","ticks":60,"impulse":{"tick":60,"serial":100,"vector":[3,2,0]}}'
```

Use the returned `result.job.job_id` for `physics.observe` and
`physics.replay`. The examples assume the first job in the project.
Omitting the observation cursor retrieves the latest summary. An older
cursor returns `cursor.expired`. To retrieve the raw artifact use
`result.job.artifact.id` and `result.job.artifact.hash` with `artifact.get`.
The same operation accepts the job's `manifest_ref` and `manifest_hash`.
Use `--out` with a new path to save the verified artifact directly.

```sh
"$ICHOR" --endpoint "$GRANT" --json physics.observe '{"job_id":"job-1"}'
"$ICHOR" --endpoint "$GRANT" --json physics.replay '{"job_id":"job-1"}'
"$ICHOR" --endpoint "$GRANT" --json artifact.get \
  '{"artifact_id":"art-job-1","expected_hash":"sha256:REPLACE_WITH_RETURNED_DIGEST"}' --out grid.ndjson
```

Without `--out`, decode `result.data_base64` to read the NDJSON. The first two
records contain the manifest and summary. Each subsequent record describes
one fixed tick. Replay reconstructs the initial scene, verifies the adapter
and scene pins and compares tick results without comparing elapsed time.
An optional `max_penetration` in metres rejects a run above that measured
limit with `quality.failed`. Its diagnostic contains the job ID for
inspecting the recorded miss.

## Manual QA

The [workloads](../../docs/research/physics/evaluation/fixtures.md) use
SI units and 60 Hz. The optional `ticks` parameter selects a prefix of
the exact workload. Omitting it requests the full duration. Long runs
execute synchronously. If the client times out while the server continues,
retry the identical launch using the original key. A replay is read-only.

| Fixture | Ticks | Workload |
| --- | ---: | --- |
| `2d-joints-v1` | 600 | 100 disks, anchored corner, 180 distance constraints and the tick-60 impulse |
| `2d-drop-stack-v1` | 3600 | 10 × 10 unit boxes over a floor |
| `3d-drop-stack-v1` | 3600 | 5 × 5 × 4 unit boxes over a floor |
| `3d-mixed-rigid-v1` | 1800 | 700 initially sleeping boxes, 200 spheres, 100 kinematic boxes and 10 fixed foundations |
| `3d-joint-chain-v1` | 1800 | 64 one-metre capsules, a fixed root pivot, Z-axis hinges and a prescribed tick-60 angular impulse |
| `queries-churn-v1` | 600 | 10,000 static boxes, 1,000 spheres, 300 checked queries per tick and 100 replacements every 60 ticks |

Compare peak body-pair contacts, maximum penetration and joint anchor
drift in metres. Inspect the per-tick sleeping counts and query results.
The reference adapter supports rotation around Z and translation along
all three axes. The chain uses tip pivots with self-contact disabled.
Continuous collision covers linear sweeps against static solids.

A completed job means the artifact was published. Its performance status
remains `incomplete`. A timing sample covers simulation and query work
before trace encoding. This single process provides no memory, hardware,
cross-platform or performance qualification. For manual comparisons follow
the [benchmark protocol](../../docs/research/physics/evaluation/benchmark.md).
Pin the engine revision, record the source digests of
`engine/physics/benchmark.blood` and `engine/physics/fixtures.blood`,
and retain the downloaded manifests and artifacts with the environment
and approved quality limits. One reference adapter leaves cross-adapter
portability incomplete.
