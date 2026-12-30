#!/bin/sh
# Keep runner tools, compiler stores and test-only functionality outside build/.
set -eu
cd "$(dirname "$0")/../.."
unset BLOOD_DB ICHOR_DELIVERY_OUT
export BLOOD_NO_VERDICT_CACHE=1 GIT_ALLOW_PROTOCOL=file
export ICHOR_BIN_DIR="$PWD/build"
tools=${ICHOR_CI_TOOLS:-$(mktemp -d)}
if [ -z "${ICHOR_CI_TOOLS:-}" ]; then
    case "${1:-}" in
        --package) sh tools/ci/build-tools.sh "$tools" ichorci ;;
        *) sh tools/ci/build-tools.sh "$tools" ichorci progress ichorplatform ;;
    esac
fi
export ICHOR_PLATFORM_CHECK="$tools/ichorplatform"
export ICHOR_CI_BIN="$tools/ichorci" ICHOR_PROGRESS_BIN="$tools/progress"
exec "$ICHOR_CI_BIN" "$@"
