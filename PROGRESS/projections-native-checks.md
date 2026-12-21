# Qualifying the native viewer

[Scope and disclosure](projections-native.md) · [Pages and ZIP checks](projections-viewer-checks.md)

## Local only

Use the existing Python 3.11+, Git, Playwright and Chromium prerequisites.
Set `ICHOR_PROJECTIONS_BIN` for v0.5.0 and `ICHOR_NATIVE_BIN` to the
absolute path of [v0.10.0 Linux amd64](https://github.com/githubnext/projections/releases/tag/v0.10.0)
([source](https://github.com/githubnext/projections/tree/6d47e79d7447e52bbd3e225f22b40502ce67c8f5)).
Check the release digest against the [workflow pin](../.github/workflows/contract-projection-comment.yml)
before execution. Set `CHROMIUM` for a system browser.

```sh
sha256sum --check --strict .github/projections/pages.sha256 .github/projections/native.sha256
python3 -B PROGRESS/tools/render.py --check
python3 -B -m unittest discover -s PROGRESS/tools
python3 -B PROGRESS/tools/smoke_viewer.py
python3 -B PROGRESS/tools/smoke_viewer.py --native
```

Require zero skips. The [synthetic Git history](tools/test_native_viewer.py)
diverges from main. Check the merge base, one addition, one modification,
one removal and two unchanged entries. The [browser](tools/smoke_viewer.py)
checks **3 → 5 → 3** cards, both revisions in Details and zero outside
requests at 1280 and 390 px in a sandboxed frame. [In-memory API tests](tools/test_native.py)
exercise the real renderer through a simulated PUT and sticky update.
They cannot establish GitHub delivery.

## Later, with separate approval

1. After Campaign GM qualifies the flow, review Ichor's trusted main
   workflow and pins. Use a disposable same-repository PR with synthetic
   changes only. First confirm the ordinary counts, diff and ZIP. Check the
   run and event each link the original base. If absent, stop at the ZIP.
2. From that clean trusted main checkout, with both commits available, use
   full SHAs and a new private directory outside the repository.

   ```sh
   python3 -I -B .github/projections/canonical-contracts/native.py review \
     "$PR" "$BASE" "$HEAD" "$REVIEW_DIR"
   ```

   Inspect **all** of `comparison.json` and the locally built `report.html`.
   Even synthetic changes can include real unchanged text. Reject sensitive
   data, unknown owners or unapproved definitions. Keep review files local.
3. Only an authorized maintainer may set `ICHOR_PROJECTIONS_NATIVE_REVIEW`
   to that exact printed value after approval. Re-run the whole trusted
   publisher for that source. Do not change either Pages variable. Verify
   the real tab, desktop and compact scopes, details, commit, link, ZIP
   and an account without the preview. Repeat on a separately reviewed
   head. A late older run must leave both the newer report and comment intact.
4. Clear the review value and inspect queued or running jobs. GitHub can
   retain [previous versions](https://github.com/github/gh-pr-artifact#viewing-artifacts)
   beyond both Actions retention periods. Upload and comment edits are
   separate writes. After an interruption, check the actual artifact's
   commit and content before retrying the current publisher. Clearing the
   value does not withdraw a published report.
