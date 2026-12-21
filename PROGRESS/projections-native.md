# Native PR Artifacts

**Off, local checks only. Campaign GM pilots first.** [GitHub's public
preview](https://github.blog/changelog/2026-12-15-pull-request-artifacts-public-preview/)
can display a self-contained HTML report in **Artifacts**. Some readers
must [enable the account preview](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts).
Ichor's [Pages pilot](projections-pages.md) stays independent and off.

## What a reviewer gets

For an approved change, **Open interactive report** in the existing bot
comment goes to `/pull/<pr>/artifacts/<number>`. The graph starts in
**Changes**. Select **All** or **Settings → Show → Everything** for unchanged
items too. Selecting a card shows Details. **Files changed** always opens
the latest source diff. Compare its head with the report's commit.

The same comment keeps [canonical definition counts and the 14-day ZIP](README.md#inspect-canonical-contract-changes-in-pull-requests).
No approved page, missing original base, zero changes, failed upload or an
unconfirmed response means no new native link. A stale or ambiguous source
cannot replace a newer result. No extra comment or automatic deletion.

## Trust and disclosure

1. The [PR job](../.github/workflows/contract-projection.yml) stays read-only.
   Its ZIP and Pages still use v0.5.0. The [default-branch workflow](../.github/workflows/contract-projection-comment.yml)
   uses only source-run metadata from Actions. It never executes PR code
   or opens the PR's ZIP.
2. A read-only job matches the repository, open same-repo PR, source
   workflow, attempts, current main and head, and original linked base.
   The [renderer](../.github/projections/canonical-contracts/native_viewer.py)
   reads Git blobs at the unique merge base and head. Both sides must
   pass the [full public inventory policy](projections-pages.md#what-becomes-public).
   Pending sound definitions block the entire graph, even unchanged.
3. [Projections v0.10.0](https://github.com/githubnext/projections/releases/tag/v0.10.0)
   compares those saved extractions with `--pr-artifact`. Check the binary,
   full decoded document, comparator, revision labels, text fallback and
   script shell. Optional browser-generated stills are omitted to keep the
   approved bytes reproducible. A digest binds the PR, base, head and
   exact HTML. Treat every field as public.
4. Only approved HTML crosses jobs in a **one-day Actions artifact**.
   The [publisher](../.github/projections/canonical-contracts/native.py)
   checks those bytes and both run attempts again under the existing
   comment lock. It uses [PUT by creator and name](https://docs.github.com/en/rest/pulls/artifacts)
   for `ichor.canonical-contracts`, `embedded_html` and the head `commit_oid`.
   Only this job gets `pull-requests: write`. The URL uses the confirmed
   artifact number. No URL from a PR or API response enters the comment.

This uses the [upstream native format](https://github.com/githubnext/projections/blob/v0.10.0/docs/setup/pull-request-artifacts.md)
with Ichor's own approval and sticky writer. The [upstream comment action](https://github.com/githubnext/projections/blob/main/docs/reference/github-action.md)
would add a second writer. [Offline checks and later pilot →](projections-native-checks.md)
