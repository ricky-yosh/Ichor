#!/bin/sh
# Build only the checkers needed by this job, outside the product tree.
set -eu
cd "$(dirname "$0")/../.."
dest=${1:?pass an absolute tooling directory}
case "$dest" in /*) ;; *) echo "Use an absolute tooling directory" >&2; exit 2;; esac
shift
mkdir -p "$dest"
export BLOOD_NO_VERDICT_CACHE=1 GIT_ALLOW_PROTOCOL=file
unset BLOOD_DB
for tool do
    case "$tool" in
        ichorci) source=tools/ci/native ;;
        delivery) source=tools/ci/delivery ;;
        progress) source=PROGRESS/native ;;
        probes) source=tools/qualification/runner ;;
        ichorplatform) source=tools/platform/native ;;
        policy)
            source=tools/ci/policy
            scratch=$(mktemp -d "$dest/resolve.XXXXXXXX")
            cp "$source/package.blood" "$scratch/"
            (cd "$scratch" && blood pkg lock)
            cmp "$source/package.lock" "$scratch/package.lock"
            (cd "$source" && blood pkg fetch --offline)
            ;;
        *) echo "Unknown CI tool: $tool" >&2; exit 2 ;;
    esac
    (cd "$source" && blood build --dev --frozen "$tool.main" -o "$dest/$tool")
done
