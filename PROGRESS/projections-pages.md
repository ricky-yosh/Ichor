# Projections Pages pilot

**Off pending explicit Ichor approval.** [Campaign GM’s viewer](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/pull/13)
and [pilot](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/pull/14)
informed this design. Ichor has [offline checks](projections-viewer-checks.md)
only. Merging this workflow never sets either opt-in or enables Pages.

**Registry blocker.** The [six sound checks](../docs/architecture/tooling/sound-design/checks.md)
are in the matrix. The public [ID list](../.github/projections/canonical-contracts/preview.py)
excludes `SOUND` and the [viewer](../.github/projections/canonical-contracts/viewer.py)
excludes their owner path. Keep publication blocked pending disclosure review
of the full definitions and a separate publisher change. Require both
[registry](tools/test_projection.py) and [owner](tools/test_viewer.py)
checks to pass before a pilot.

After a successful deployment the [sticky comment](README.md#inspect-canonical-contract-changes-in-pull-requests)
links **Open interactive report** to
`https://ricky-yosh.github.io/Ichor/projections/pr-<number>/`. **Changes**
filters the graph. **All** (compact **Settings → Show → Everything**)
shows the full graph. Selecting a card highlights it. The standalone viewer
has no workbench Details panel or card-to-diff link. Use **Files changed**
for the current PR text. Newer counts and the 14-day ZIP can coexist with
an older page, identified by its report head.

## What becomes public

Assume anyone can enumerate, cache or copy pages. The root is a fixed
message. Each full HTML file contains the pinned scripts and a compressed
[comparison](../.github/projections/canonical-contracts/viewer.py).

- **Both complete snapshots** include added, removed, modified and unchanged
  contracts, even on a zero-change PR. Each entry has the ID as ID and label,
  kind `contract`, an approved repository-relative owner path and **full
  definition text**. This includes Markdown, links and indented bullet
  continuations. Owner moves affect comparison. Text supplies the snippets.
  Any names or secrets written inside a definition would be public too.
  Validation limits structure and size. It cannot judge sensitivity.
- The comparison includes statuses, IDs, order and steps, full merge-base
  and head SHAs as commits and refs, graph and definition digests, schema,
  projection, extractor, renderer, version, comparator and attribution
  metadata, and a notice naming `before.json` and `after.json` with short SHAs.
  There are no relationship edges, ZIP evidence arrays, extraction commands,
  author or branch fields, general file contents or linked documents.
- The [parser](tools/contract_definitions.py) supplies one definition per ID.
  Each side must have 1–1,000 entries within 512 KiB, approved owners and
  [ID families](../.github/projections/canonical-contracts/preview.py) with
  two or three ASCII digits. Text is bounded to 8,192 printable characters
  or line feeds per entry. These checks apply to every entry on both sides.
  Legacy records stay ID-only until a newer eligible comparison replaces them.

## Trust and retention

The [publisher](../.github/workflows/contract-projection-pages.yml) runs
from trusted main. It checks repository and workflow identity, same-repo
open PR against main, current head, attempt, original base and artifact
metadata. The independent ZIP comment can use a unique commit association
when the run omits its PR list. Pages requires the run's linked base.
A read-only job re-extracts from Git blobs, checks counts and renders saved
snapshots in isolation. It verifies the binary, HTML shell and entire decoded
document. No submitted HTML, ZIP contents or PR code enter the publisher.

Only staging writes `projections-state:reports.json`, with a repository-wide
Contents grant. Restrict writers and protect main. Public Git history retains
PR numbers, changed IDs and counts, source run/order/attempt, artifact ID and
expiry, publisher run/attempt, base and head SHAs and, for new graphs, merge
base and snapshot digest. It stores no definition text. Every deployment
rebuilds all retained pages. Stale runs cannot replace newer ones. Only deploy
gets Pages write and OIDC. After approval it rechecks the site, inventory,
upload, source and new expirations. Only comment writers share a comment lock.

Eligible updates and the daily 04:17 UTC sweep keep open PRs and remove
closed or merged pages on the first successful reconciliation at least
30 days after `closed_at`. Reopening before removal cancels expiry. After a
successful removal the bot marks the link expired and keeps counts. Failed
comments retry even if reopened. Restoring a removed page needs a fresh
eligible comparison. Pruning cannot erase history, downloads or caches.

## Future pilot and recovery

1. Recheck ownership, variables and queued runs. At review the public repo
   reported `has_pages: false` and Pages returned 404. This build owns the
   whole project site. If another site exists, first integrate the reports
   subtree into its build. Never replace its root.
2. With separate approval, initialize a missing dedicated orphan state branch
   with `reports.json` containing `{"live":{},"pending":null}`. Preserve any
   existing state. Protect the `github-pages` environment for main and use
   [Actions as the Pages source](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
3. Approve the full public inventory before setting **both** repository
   variables `ICHOR_PROJECTIONS_PAGES=enabled` and
   `ICHOR_PROJECTIONS_VIEWER=public-contracts-v1`. This covers **all**
   eligible PRs. Use a fresh synthetic PR, inspect the aggregate before
   approval and verify anonymous delivery, both scopes, fallback and a second
   coexisting PR. Dispatch **Ichor projection previews** on main with an
   eligible open PR run ID to backfill, or blank to reconcile.
4. Monitor sweeps. Invalid data, missing retained commits or a failed pin
   stop the aggregate, including cleanup. Restore access or repair the
   confirmed inventory before retrying. Use a fresh dispatch after a skipped
   deployment or a failed guard with **Publish aggregate** skipped. Partial
   reruns cannot reuse another attempt's upload. For ambiguous failure,
   cancellation or missing job history, compare the site with both inventories.
   Restore only the confirmed set as `live` with `pending` null and reconcile
   expiry notices before discarding their records.
5. Removing either switch stops future publications **and sweeps**. Inspect
   queued and in-flight runs separately. Turning off publication leaves
   already deployed pages online.
