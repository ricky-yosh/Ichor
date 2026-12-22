# Native PR Artifacts

**No report until separately approved. Campaign GM pilots first.**
[GitHub PR Artifacts](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts)
is the only delivery path. The feature is in public preview and may
require a reader to enable it.

## What reviewers see

The bot updates one comment with the [comparison scope](README.md#inspect-canonical-contract-changes-in-pull-requests),
head, status, **Files changed** and Actions run. A verified comparison
adds counts. Checking, failure, no changes, disabled delivery, missing
base evidence, missing approval or pending confirmation give no report link.
An ambiguous or superseded run cannot update the comment. Compare its
head with the current diff.

After confirmation, **Open interactive report** goes to the numbered
artifact on this PR. Select a card for Details. Switch from **Changes**
to **All** or **Settings → Show → Everything** to see unchanged entries.

## What leaves the runner

The read-only PR comparison uses temporary JSON for its Actions summary.
The [trusted workflow](../.github/workflows/contract-projection-comment.yml)
uses GitHub event and API metadata, then recomputes the counts from
immutable Markdown blobs. It runs only trusted `main` code. No report,
HTML, JSON file or archive passes between jobs. No hosted site or
download fallback is created.

Treat the native HTML as public. **Changes is a filter.** Review the
[entire comparison](../.github/projections/canonical-contracts/viewer.py).

- Both snapshots include every added, modified, removed and unchanged
  ID, its label, kind, approved owner path and full definition, including
  Markdown links and indented continuations. Text can contain sensitive
  data. No linked documents, general file contents or evidence arrays.
- The [parser](tools/contract_definitions.py) must find one definition per
  ID. Check approved [families](../.github/projections/canonical-contracts/preview.py)
  and owners on both sides, 1–1,000 entries, at most 8,192 printable
  characters or line feeds per definition and 512 KiB per graph.
  [Pending sound checks](tools/projection_scope.py) count in the ordinary
  comparison. Any one on either side blocks the entire viewer.
- Include both commit IDs, hashes, statuses, order, steps and toolchain,
  schema, projection, renderer, comparator and attribution metadata.
  The pinned [native renderer](../.github/projections/canonical-contracts/native_viewer.py)
  verifies the complete decoded document, labels, text alternative and
  script shell. Omit optional browser-generated images.

## Publication boundary

Only the [default-branch writer](../.github/projections/canonical-contracts/native.py)
gets PR write access. The Git reader and renderer run without its token.
Require a successful comparison, changed IDs, the same repository and
open PR, original base in the event and source run, current main and head,
current attempts and approval for the exact HTML, PR, base and head.

[GitHub’s API](https://docs.github.com/en/rest/pulls/artifacts) receives
the HTML directly in the JSON `body` of a PUT with type `embedded_html`
and the full head `commit_oid`. Use `ichor.canonical-contracts.<full-head-sha>`
so an in-flight write cannot replace a different head's report. Reuse
identical content on retry and refuse a mismatch at the same name.
Verify the bot, number, ID, body and current head on readback before
linking. The single comment follows the new artifact number. Older
reports may remain accessible.

[Local checks, approval and recovery →](projections-native-checks.md)
