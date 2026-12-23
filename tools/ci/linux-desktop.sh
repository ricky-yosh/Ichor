#!/bin/sh
# A strict diagnostic on a disposable Ubuntu runner. Never package fallback stubs.
set -eu
test "$(uname -sm)" = 'Linux x86_64'
: "${RUNNER_TEMP:?Run only on a disposable GitHub-hosted runner}"
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
    libwayland-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev \
    libxkbcommon-dev libxcb1-dev libxcb-randr0-dev mesa-vulkan-drivers \
    clang-19 lld-19
# Rune embeds WGSL with C23 #embed. Keep headless CI on Clang/LLD 18.
export PATH="/usr/lib/llvm-19/bin:$PATH"
scratch=$(mktemp -d "$RUNNER_TEMP/rune.XXXXXX")
curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
    --connect-timeout 20 --max-time 180 --retry 3 \
    https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-x86_64-release.zip \
    -o "$scratch/wgpu.zip"
(cd "$scratch" && printf '%s  wgpu.zip\n' 95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a | sha256sum --check --strict)
unzip -q "$scratch/wgpu.zip" 'include/webgpu/*.h' lib/libwgpu_native.so -d "$scratch"
sudo install -d /usr/local/include/webgpu
sudo install -m 644 "$scratch"/include/webgpu/*.h /usr/local/include/webgpu/
sudo install -m 755 "$scratch/lib/libwgpu_native.so" /usr/local/lib/
sudo ldconfig
uname -smr
blood --version
clang --version
ld.lld --version
export GIT_ALLOW_PROTOCOL=file
blood pkg lock
git diff --exit-code HEAD -- package.lock
blood pkg fetch --offline
status=0
for app in editor player; do
    echo "Building ichor$app.main"
    if blood build --release "ichor$app.main" -o "$scratch/ichor-$app"; then
        readelf -d "$scratch/ichor-$app" | grep 'NEEDED.*libwgpu_native'
        "$scratch/ichor-$app" --help
    else
        echo "Release compilation failed for $app (exit $?)" >&2
        status=1
    fi
done
exit "$status"
