# Local package delivery

This profile packages a pinned Blood game for the macOS arm64 development
host. It supports development and release compiler configurations. The local
installer trusts a SHA-256 digest supplied independently by the authorized
builder. It does not sign packages or contact an update service.

## Publish

The server operator chooses the trusted source and export roots. Clients
cannot supply a compiler command, executable path or destination.

1. Build and restart the game against a published content generation.
2. Call `export.prepare` with `project_id`, `revision`, `content_generation`,
   `project_snapshot` from content, `build_digest`, `roots`, `current_only`
   and a fresh `idempotency_key`. Include the descriptor's runtime roots,
   seeded lookups and fallback choices. An object reference must resolve to
   a product of the declared kind. The bundle contains the transitive closure.
3. Call `export.publish` with the resulting `job_id`, or `job.cancel` with
   that ID and its own key. A current-only job checks the source, scene
   and content again. A historical job preserves its original bytes and
   reports them as stale if the project changes. Both require current rights.
4. Recover a lost reply with `export.get` and the job ID. A successful
   job returns `package_hash` and the manifest. Only the job commits a
   publication. Ignore unreferenced objects and staging directories.
   The package directory is `EXPORT_ROOT/PACKAGE_HASH`.

The manifest covers the generated runtime bridge, module descriptor,
executable, scenes, content recipes and product hashes, notices and toolchain.
SHA-256 covers the exact manifest bytes. The exporter adds no local paths,
timestamps, preview choices or job IDs to that manifest. It hashes the
compiler output and content verbatim.
The package contains `game`, `manifest.json`, `content.json`, `scenes.json`
and `NOTICE.txt`. Symbols stay in the source workspace.

## Install and update

Build the local utility in the repository. Use a private, dedicated directory
for each game's installation. Use the package hash from the trusted job.

```sh
blood build --release ichorcmd.install.main -o ichor-install
./ichor-install verify "$package_a" "$hash_a"
./ichor-install install "$home" "$package_a" "$hash_a"
./ichor-install status "$home"
./ichor-install install "$home" "$package_b" "$hash_b" mapping.json
./ichor-install rollback "$home" "$hash_b"
./ichor-install install "$home" "$package_b" "$hash_b"
./ichor-install uninstall "$home" "$hash_b"
```

The status includes the verified release directory and save identity.
Run `game` from that directory. It accepts a JSON fixed-tick frame and emits
the next frame. The installer never executes an incoming package.

The descriptor version is the save version. A patch at the same version
rechecks every saved reference and preserves the save bytes. A newer version
needs a forward migration. Every collected key or route must map once. A sample
`mapping.json` for the native fixture follows.

```json
{
  "from_version": 1,
  "to_version": 2,
  "mappings": [
    {
      "before": {"id": "key", "asset_id": "rare-room"},
      "after": {"id": "vault-key", "asset_id": "rare-room"}
    },
    {
      "before": {"id": "route", "asset_id": "arena-fallback"},
      "after": {"id": "upper-route", "asset_id": "arena-fallback"}
    }
  ]
}
```

The game records progress with `save_progress` and the identity returned by
`installed`. A local player can spend a saved unlock once with
`./ichor-install use "$home" "$hash_b" "$save_hash" vault-key`. Both hashes
must still match. Save hashes and releases live under separate directories.
A single atomic replacement of `installed.json` selects both. If updating
fails, reopen the previous release and correct the missing or ambiguous
mapping before retrying. Rollback reopens A's compatible save. Retrying B
restores B's latest progress. The two branches stay separate. Uninstall
removes known releases and retains saves for reinstall.

Run `blood test --engine native engine/delivery --timeout 300` for the
native package and recovery tests. These cover the local profile only.
