#!/bin/sh
# Run after building the release editor on macOS.
set -eu
cd "$(dirname "$0")/../.."
test "$(uname -s)" = Darwin
test -x build/ichor-editor
contents=build/Ichor.app/Contents
mkdir -p "$contents/MacOS"
# Provide the same usage descriptions to both the app and the helper.
# The helper carries its own Info.plist in the executable.
info=build/ichor-speech.plist
install -m 644 tools/speech/Info.plist "$info"
plutil -replace CFBundleExecutable -string ichor-speech "$info"
plutil -replace CFBundleIdentifier -string org.ichor.editor.speech "$info"
plutil -remove CFBundlePackageType "$info"
xcrun swiftc -target "$(uname -m)-apple-macosx15.0" -O -swift-version 5 -module-cache-path build/swift-cache \
    -Xlinker -sectcreate -Xlinker __TEXT -Xlinker __info_plist -Xlinker "$info" \
    tools/speech/Dictate.swift -o "$contents/MacOS/ichor-speech"
install -m 644 tools/speech/Info.plist "$contents/Info.plist"
install -m 755 build/ichor-editor "$contents/MacOS/ichor-editor"
