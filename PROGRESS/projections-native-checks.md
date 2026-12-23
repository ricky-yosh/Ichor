# Qualifying the native viewer

[Scope and disclosure](projections-native.md) · [Comparison](README.md#inspect-canonical-contract-changes-in-pull-requests)

## Local only

Use the [Blood workspace](../integration/README.md), Python 3.11+, Git,
Playwright and Chromium. Set `ICHOR_NATIVE_BIN` to
the absolute path of [Projections v0.10.0 Linux amd64](https://github.com/githubnext/projections/releases/tag/v0.10.0).
Verify the release digest against the [workflow pin](../.github/workflows/contract-projection-comment.yml)
before use. Set `CHROMIUM` for a system browser.

```sh
sha256sum --check --strict .github/projections/native.sha256
python3 -B PROGRESS/tools/render.py --check
export BLOOD_NO_VERDICT_CACHE=1
for group in progress projections renderer browser; do
    blood test integration/ --tag "$group" --engine native --timeout 600 || exit 1
done
```

Require zero skips. The [synthetic history](../integration/history_tests.blood)
diverges from main. The [browser](../integration/browser_tests.blood) checks
**3 → 5 → 3** cards, both revisions in Details and zero outside requests
at 1280 and 390 px in a sandboxed frame. [Publisher tests](../integration/native_tests.blood)
use a simulated API for approval, stale attempts, delivery and recovery.
These checks cannot establish live GitHub behavior.

## Later, with separate approval

1. After Campaign GM qualifies the flow, review Ichor's trusted main
   workflow and pins. Use a disposable same-repository PR with synthetic
   changes only. Confirm counts and **Files changed** with no report link.
   Check the event and run both identify the original base. Stop if either
   is missing or the [inventory](projections-native.md#what-leaves-the-runner)
   is outside scope.
2. In that clean trusted main checkout with both commits available, supply
   full SHAs and a new private directory outside the repository.

   ```sh
   python3 -I -B .github/projections/canonical-contracts/native.py review \
     "$PR" "$BASE" "$HEAD" "$REVIEW_DIR"
   ```

   Inspect all of `comparison.json` and `report.html` locally. Even synthetic
   changes can include real unchanged text. Reject sensitive data, unknown
   owners or unapproved definitions. Keep the review files local.
3. Only an authorized maintainer may set `ICHOR_PROJECTIONS_NATIVE_REVIEW`
   to the printed value after approval. Rerun the trusted publisher for
   that source. Verify the real tab, desktop and compact scopes, Details,
   commit, sticky link and an account without the preview. Check a
   separately approved new head. Expect a new number in the same comment.
   Retry the same head and require the same number. A late older run
   must leave both the newer artifact and comment intact.
4. Clear the review value and inspect queued and running jobs. A PUT and
   a comment edit are separate writes. If the PR advances during upload,
   the head check can stop the link while GitHub retains the old version.
   After interruption check the artifact's commit and content before
   retrying the current publisher.
   GitHub can retain [earlier versions](https://github.com/github/gh-pr-artifact#viewing-artifacts).
   Clearing the value or retiring an old delivery path does not delete
   historical artifacts, comments or previously published content.
