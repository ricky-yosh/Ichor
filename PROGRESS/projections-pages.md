# Projections Pages pilot

**Off. Campaign GM goes first.** Review the GM pilot before opting Ichor in.
The [artifact and sticky comment](README.md#inspect-canonical-contract-changes-in-pull-requests)
continue independently. This is CI tooling with no engine verification claim.

## Public surface

The stable path is `/Ichor/projections/pr-<number>/`. An example
**Open interactive report** link for PR 9 would be
`https://ricky-yosh.github.io/Ichor/projections/pr-9/`.
Each page contains the project label and coverage note, expandable Added,
Modified and Removed groups, counts and changed contract IDs. The PR number
is in the URL. The root contains a generic message. Assume anyone can read,
enumerate or copy these pages. Search indexing hints provide no privacy.

The [PR 9](https://github.com/ricky-yosh/Ichor/pull/9) merge (`6d51196` to `59d9bf9`) adds
`SUPPORT-001` and `SUPPORT-002`, modifies `AG-DEBUG-001`, `AG-DIAG-001`,
`AG-DIAG-002` and `SES-DEBUG-011`, and removes none. A local reproduction
with the checksum-pinned Projections 0.5.0 binary found **223 before and
225 after entities** in the gzip/base64 document inside the HTML. The
merged tree has 26 owner files. The decoded document matched the saved
JSON, including 219 unchanged contracts, definition text, owners, file
evidence and extraction provenance.
`changesOnly` changes the view. The full 14-day Actions ZIP stays separate.

The [workflow](../.github/workflows/contract-projection-pages.yml) gates
preparation and deployment on the repository variable. The
[publisher](../.github/projections/canonical-contracts/pages.py) checks
repository identity and the main ref. Staging and the predeploy guard
also require the publisher revision to match the current main tip.
The publisher never opens the ZIP. It validates the same-repository
workflow, attempt, artifact, PR association, default base and current head.
A read-only job applies the [shared parser](tools/contract_definitions.py)
to Git blobs at the original merge base and head. It compares counts with
the artifact name. Missing original base, ambiguous association, invalid
data or unreviewed ID families leave the previous report intact. An artifact-only comment can still use
a unique commit association when the run omits its PR list. Pages needs
the original base SHA from the run. The [pinned renderer](../.github/projections/canonical-contracts/preview.py)
accepts only listed families and two or three ASCII digits. No definitions,
unchanged IDs, owner paths, commit metadata, PR HTML, scripts or external
assets enter the site. Review changes to the allowlist and update the
workflow checksum together.

## Retention and recovery

The isolated staging job alone has Contents write permission to update
`reports.json` on a dedicated `projections-state` branch. The token's scope
is repository-wide. Protect main and restrict state writers. **Git history
is public too.** It retains sanitized changed IDs and counts, PR numbers,
base and head SHAs, source run IDs, sequence and attempt, artifact IDs and
expiry, and publisher run/attempt. Removing a page does not erase that
history, prior downloads or caches. The sticky comment includes counts,
report head, links to the run and available artifact, and ordering metadata.

The sticky comment and Pages workflows share a serialized queue. Staging
checks the previous deployment attempt before promoting its inventory.
A skipped deployment preserves the prior successful set. A delayed older run
cannot replace a newer run, even on rerun. Ignore the stale update as
a whole, leaving unrelated pruning to the next reconciliation. Each
deployment recreates all retained reports. Only the deployment job has
Pages write and OIDC. Only the comment jobs write PR comments. A newer
artifact can coexist with a previously published page identified by its head.

At 04:17 UTC daily and during eligible updates, reconcile GitHub PR state.
Retain open PRs and prune at the first successful reconciliation at least
30 days after `closed_at`, including merges. Reopening before expiry cancels
pruning, including during environment approval. After deployment, mark
the link expired and keep counts. Retry failed notifications on the next
reconciliation. If the PR reopened after removal, finish the expiry notice
without blocking other PRs. Restoring the page needs a fresh comparison
on an open PR. Recheck eligibility after environment approval.
Monitor scheduled runs for delays or inactivity shutdown.

## Future operator checklist

1. After GM review, recheck site ownership. At inspection GitHub reported
   `has_pages: false` and the Pages API returned 404. This workflow assumes
   exclusive ownership of a new project site. If a site now exists, stop
   and integrate the report subtree into its full build before opting in.
2. Provision the dedicated orphan state branch with only `reports.json`
   containing `{"live":{},"pending":null}`. Protect the `github-pages`
   environment for main, select GitHub Actions as the Pages source and
   review the public exposure above. No workflow enables Pages.
3. Only with approval set the repository variable `ICHOR_PROJECTIONS_PAGES`
   to `enabled`. Dispatch **Ichor projection previews** on main with an
   eligible projection run ID for an open PR with an available artifact,
   or leave it blank to reconcile existing records. The merged PR 9 is
   historical evidence only. Verify two PRs, fallback links, stale rejection
   and cleanup. Use a fresh dispatch after a skipped deployment or a failed
   guard with a skipped **Publish aggregate** step.
   Recovery stops on ambiguous submission, cancellation, missing job history
   or invalid inventory. Check the live site against both saved inventories
   before restoring the confirmed set as `live` with `pending` null. If the
   deployment succeeded, reconcile comments before dropping expiry records.
4. Disabling the variable stops new deployments **and cleanup**. It does
   not unpublish an existing site. Check in-flight runs separately and
   coordinate removal if needed.

Run these offline checks from the repository root.

```sh
python3 -B -m unittest discover -s PROGRESS/tools
python3 -B PROGRESS/tools/render.py --check
```

[Pages deployment requirements](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
· [GitHub concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
