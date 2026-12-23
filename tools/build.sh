#!/bin/sh
# Build the headless tools. Development binaries are opt-in.
set -eu
cd "$(dirname "$0")/.."
case "$(blood --version)" in
    "blood 0.0.19 "*) ;;
    *) echo "Ichor requires Blood 0.0.19" >&2; exit 1 ;;
esac
case "${1:-release}" in
    release|dev) ;;
    *) echo "usage: sh tools/build.sh [release|dev]" >&2; exit 2 ;;
esac
mkdir -p build
blood build --release ichorcmd.server.main -o build/ichord
blood build --release ichorcmd.cli.main -o build/ichor
blood build --release ichorcmd.install.main -o build/ichor-install
if [ "${1:-release}" = dev ]; then
    blood build --dev ichordev.server.main -o build/ichord-dev
    blood build --dev ichordev.cli.main -o build/ichor-debug
fi
