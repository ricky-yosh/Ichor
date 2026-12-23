#!/bin/sh
# Install into a new, disposable directory. Optional local inputs use the same pins.
set -eu
umask 077
if [ "$#" -ne 1 ] && [ "$#" -ne 3 ]; then
    echo "usage: sh tools/ci/install.sh NEW_DIR [BLOOD_GIT_DIR ARCHIVE]" >&2
    exit 2
fi
version=0.0.19
commit=2d107f137191b2c89b36998034017627a48fbf34
case "$(uname -sm)" in
    'Linux x86_64')
        target=linux-x86_64
        sha=1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8 ;;
    'Darwin arm64')
        target=macos-arm64
        sha=7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128 ;;
    *) echo "Unsupported CI host: $(uname -sm)" >&2; exit 1 ;;
esac
mkdir -- "$1"
root=$(cd "$1" && pwd -P)
export HOME="$root/home" GIT_TERMINAL_PROMPT=0
mkdir "$HOME"
archive="blood-$version-$target.tar.gz"
url=https://github.com/anomalyco/blood
# Cache only the original archive and a Git object bundle, never an installer,
# executable, working tree, Git configuration, compiled store or test verdict.
downloads=${ICHOR_DOWNLOADS:-$root}
mkdir -p -- "$downloads"
if [ "$#" -eq 3 ]; then
    test -d "$2"
    repo=$(cd "$2" && pwd -P)
    cp -- "$3" "$root/$archive"
elif [ -f "$downloads/$archive" ]; then
    cp -- "$downloads/$archive" "$root/$archive"
else
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --connect-timeout 30 --max-time 600 --retry 3 \
        "$url/releases/download/v$version/$archive" -o "$root/$archive"
fi
bundle="$downloads/source.bundle"
if [ "$#" -eq 1 ] && [ -f "$bundle" ]; then
    # A depth-one bundle needs its shallow boundary restored before fetch.
    git init --quiet "$root/source"
    printf '%s\n' "$commit" > "$root/source/.git/shallow"
    git -C "$root/source" fetch --quiet "$bundle" "refs/tags/v$version:refs/tags/v$version"
    git -C "$root/source" checkout --quiet --detach "v$version"
else
    git clone --no-local --quiet --depth 1 --branch "v$version" -- "${repo:-$url.git}" "$root/source"
fi
git -C "$root/source" fsck --strict --no-dangling
if [ "$(git -C "$root/source" rev-parse HEAD)" != "$commit" ]; then
    echo "Unexpected Blood source revision" >&2
    exit 1
fi
# The pinned upstream installer checks the digest and archive entries before extraction.
printf '%s  %s\n' "$sha" "$archive" > "$root/SHA256SUMS.txt"
sh "$root/source/tools/install/install.sh" --repo anomalyco/blood --version "$version" \
    --archive "$root/$archive" --checksums "$root/SHA256SUMS.txt" --root "$root/compiler"
test "$(cat "$root/compiler/default/.archive-sha256")" = "$sha"
"$root/compiler/bin/blood" --version
if [ "$#" -eq 1 ] && [ "$downloads" != "$root" ]; then
    if [ ! -f "$downloads/$archive" ]; then cp -- "$root/$archive" "$downloads/"; fi
    if [ ! -f "$bundle" ]; then git -C "$root/source" bundle create "$bundle" "refs/tags/v$version"; fi
fi
