#!/bin/sh
# Assemble the two local Rune applications from the release binaries.
set -eu
cd "$(dirname "$0")/../.."
test "$(uname -s)" = Darwin
sh tools/speech/package.sh
editor=build/Ichor.app/Contents
for name in ichor ichord; do
    install -m 755 "build/$name" "$editor/MacOS/$name"
done

player="build/Ichor Player.app/Contents"
mkdir -p "$player/MacOS"
install -m 755 build/ichor-player "$player/MacOS/ichor-player"
info="$player/Info.plist"
install -m 644 "$editor/Info.plist" "$info"
plutil -remove NSMicrophoneUsageDescription "$info"
plutil -remove NSSpeechRecognitionUsageDescription "$info"
plutil -replace CFBundleExecutable -string ichor-player "$info"
plutil -replace CFBundleIdentifier -string org.ichor.player "$info"
plutil -replace CFBundleName -string "Ichor Player" "$info"
plutil -replace CFBundleDisplayName -string "Ichor Player" "$info"
