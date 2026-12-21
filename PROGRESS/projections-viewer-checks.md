# Checking a Projections viewer upgrade

[Public inventory and operator checklist](projections-pages.md) ·
[Upstream v0.5.0](https://github.com/githubnext/projections/releases/tag/v0.5.0)

## Offline smoke test

Use a reviewed checkout, Python 3.11+, Git and the checksum-verified Linux
amd64 binary. Set `ICHOR_PROJECTIONS_BIN` to its absolute path. The browser
check also needs an existing Python Playwright and Chromium environment.
Set `CHROMIUM` for a system browser. No GitHub token or Pages site is needed.

```sh
sha256sum --check --strict .github/projections/pages.sha256
python3 -B PROGRESS/tools/render.py --check
python3 -B -m unittest discover -s PROGRESS/tools
python3 -B PROGRESS/tools/smoke_viewer.py
```

With the six [sound checks](projections-pages.md) present, the original
tests at `079252c` fail `test_projection_matches_registry_and_preview_allowlist`
and `test_owner_allowlist_covers_registry`. The
[revised checks on main](https://github.com/ricky-yosh/Ichor/blob/1631e9ee32ff6acba0755f5d8b035318d72db564/PROGRESS/tools/projection_scope.py)
account for those six separately. Passing them leaves the sound owners
and definitions excluded from publication.

Require the binary-dependent tests to run without skips. The [fixture](tools/test_viewer.py)
changes `RENDER-SNAP-777` from Silver Airlock to Amber Airlock, adds
`SUPPORT-778` and removes `QUAL-09`. The [browser test](tools/smoke_viewer.py)
checks both snippets, card selection and **3 → 5 → 3** cards through
Changes → Everything → Changes at 1280 and 390 px, including unchanged
`SVC-UI-001`. It blocks external requests. [Retention tests](tools/test_pages_pipeline.py)
mix legacy live and pending records with two new graphs, prune at day 30,
and reject digest drift even in unchanged text.

For a larger control, [PR 9](https://github.com/ricky-yosh/Ichor/pull/9)
compared `6d51196..d30d689`. A local rebuild with the base definition gave
223 before and 225 after, including 219 unchanged, two additions, four
modifications and no removals. Compare the decoded HTML document with the
local JSON, then both entity arrays and the comparison with the public
version. Expect the same entities minus ZIP evidence, different extraction
provenance and notice, and **6 → 225 → 6** in the browser. Never execute
uploaded HTML. This merged PR is historical evidence only.

Offline Chromium 156 reproduced these counts and matching graph text at
both widths with no external requests. Initial Changes and Everything
screenshots matched. The return to Changes differed by a few pixels. Both
inputs were rebuilt locally. The Actions ZIP download was unavailable.

## Before changing pins

1. Keep publishing off. Inspect the upstream release, licenses, scripts,
   renderer, data schema and network behavior. Verify the new binary against
   its independent release checksum. Review any new public fields or wider
   limits and require a fresh opt-in for broader disclosure.
2. Regenerate a trusted reference locally. Decode the `projections-export`
   document, including removed and unchanged entries. Compare it with
   [the exact expected payload](../.github/projections/canonical-contracts/viewer.py).
   Independently hash the entire HTML shell excluding only the paired nonce
   and encoded document. Investigate every change before updating pins.
3. Update the [PR producer](../.github/workflows/contract-projection.yml),
   [publisher](../.github/workflows/contract-projection-pages.yml),
   viewer pins, tests and [publisher checksums](../.github/projections/pages.sha256)
   together. Repeat the controls above, including rejection, retained
   inventory and expiry. A local pass provides no live deployment evidence.
