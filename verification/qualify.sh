#!/bin/sh
# Run from the checkout root after fetching the pinned test dependencies.
set -eu
umask 077
export BLOOD_NO_VERDICT_CACHE=1
unset ICHOR_SERVER ICHOR_DISPOSABLE ICHOR_SEED ICHOR_REPLAY ICHOR_EXPECT
production=""
if [ "$#" -ne 0 ]; then
    test "$#" -eq 2 && test "$1" = "--ci-server" || exit 2
    production=$2
    test -f "$production"
fi
work=$(mktemp -d "${TMPDIR:-/tmp}/ichor-qualify.XXXXXXXX")
work=$(cd "$work" && pwd -P)
export ICHOR_BIN_DIR="$work/bin"
export ICHOR_EVIDENCE="$work/evidence"
export ICHOR_MUTANT="$work/bin/ichord-mutant"
mkdir -p "$ICHOR_EVIDENCE" "$ICHOR_BIN_DIR" "$work/clean"
printf 'Qualification working copies and evidence in %s\n' "$work"

# Capture the same sources for the two builds before either generates any cache files.
cp workspace.blood package.lock "$work/clean/"
for manifest in */package.blood tools/platform/bench/package.blood; do
    [ -f "$manifest" ] || continue
    member=${manifest%/package.blood}
    mkdir -p "$work/clean/$(dirname "$member")"
    cp -R "$member" "$work/clean/$member"
done
cp -R "$work/clean" "$work/mutant"
source_file=engine/scene/transaction.blood
# Simulate a partial batch commit after validation. The receipt and event stay intact.
awk '
    { print }
    /^    next\.revision = draft\.revision$/ {
        print "    if method == \"author.batch.apply\" { next.scenes[0].objects[0].name = \"Root\" }"
        matches++
    }
    END { if (matches != 1) exit 1 }
' "$work/clean/$source_file" > "$work/mutant/$source_file"
diff -u "$work/clean/$source_file" "$work/mutant/$source_file" > "$ICHOR_EVIDENCE/mutation.diff" || test "$?" = 1

if command -v sha256sum >/dev/null; then
    set -- sha256sum
else
    set -- shasum -a 256
fi
for tree in clean mutant; do
    (
        cd "$work/$tree"
        find . -type f -exec "$@" {} + > "$ICHOR_EVIDENCE/$tree.sha256"
        LC_ALL=C sort -o "$ICHOR_EVIDENCE/$tree.sha256" "$ICHOR_EVIDENCE/$tree.sha256"
    )
done
if [ -n "$production" ]; then
    # CI compiled this server with a fresh store. Require the exact same sources.
    cmp "$production" "$ICHOR_EVIDENCE/clean.sha256"
    cp build/ichord "$ICHOR_BIN_DIR/ichord"
fi
{
    blood --version
    git rev-parse HEAD
    uname -smr
    clang --version
    "$@" "$ICHOR_EVIDENCE"/*.sha256 "$ICHOR_EVIDENCE/mutation.diff"
} > "$ICHOR_EVIDENCE/build.txt"

# Separate compiler stores prevent a previous run or the other build from supplying definitions.
(
    set -x
    cd "$work/clean"
    export BLOOD_DB="$work/db-clean"
    blood pkg fetch --offline
    blood build ichorcmd.cli.main --dev -o "$ICHOR_BIN_DIR/ichor"
    if [ -z "$production" ]; then
        blood build ichorcmd.server.main --release -o "$ICHOR_BIN_DIR/ichord"
    else
        echo "Using CI release server from tools/build.sh dev"
    fi
    blood build ichordev.cli.main --dev -o "$ICHOR_BIN_DIR/ichor-debug"
    blood build ichordev.server.main --dev -o "$ICHOR_BIN_DIR/ichord-dev"
    cd "$work/mutant"
    export BLOOD_DB="$work/db-mutant"
    blood pkg fetch --offline
    blood build ichorcmd.server.main --release -o "$ICHOR_MUTANT"
) >> "$ICHOR_EVIDENCE/build.txt" 2>&1
"$@" "$ICHOR_BIN_DIR"/* >> "$ICHOR_EVIDENCE/build.txt"

cd "$work/clean"
export BLOOD_DB="$work/db-tests"
if ! blood test verification/ --engine native --timeout 1800 --show-output > "$ICHOR_EVIDENCE/run.log" 2>&1; then
    cat "$ICHOR_EVIDENCE/run.log"
    exit 1
fi
cat "$ICHOR_EVIDENCE/run.log"
# Run both commands as emitted, with new stores, processes, projects and symbolic bindings.
for witness in original minimized; do
    set -- "$ICHOR_EVIDENCE"/.scene-evidence*/"$witness.sh"
    test "$#" = 1
    test -f "$1"
    export BLOOD_DB="$work/db-$witness"
    sh "$1" > "$ICHOR_EVIDENCE/replay-$witness.log" 2>&1 || {
        cat "$ICHOR_EVIDENCE/replay-$witness.log"
        exit 1
    }
    cat "$ICHOR_EVIDENCE/replay-$witness.log"
done
printf 'Verified both witnesses. Retain %s for replay.\n' "$work"
