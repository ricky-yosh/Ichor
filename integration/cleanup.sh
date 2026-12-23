#!/bin/sh
# A failed native test assertion calls _exit, skipping deferred cleanup.
# Keep this guard outside the test process group. Only its private stdin
# can disarm it. It only removes a directory that it creates itself.
set -eu
umask 077
cli=$1
root=$(mktemp -d /tmp/ichor-check-XXXXXXXX)
cd -P "$root"
pwd -P
if ! IFS= read -r done || test "$done" != done; then
    # The case may exit before its process group is reaped. Use the owner
    # grants of this fixture only. Never guess PIDs or signal reused IDs.
    find "$(pwd -P)" -type f -name owner.grant -exec \
        "$cli" --endpoint {} --json server.stop '{ }' \; >/dev/null 2>&1 || :
    # The project launcher detaches and keeps its session outside the root.
    find . -type f -path '*/.ichor/local-session' -exec sh -c '
        cli=$1
        shift
        for session do
            "$cli" close "${session%/.ichor/local-session}" >/dev/null 2>&1 || :
        done
    ' sh "$cli" {} +
fi
find . -depth ! -name . -delete
rmdir "$root"
