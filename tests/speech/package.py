"""Check the macOS bundle without launching it or requesting any access."""
import plistlib
import re
import subprocess
from pathlib import Path

if not __debug__:
    raise SystemExit("The speech package check requires Python assertions")


def minimum_os(binary):
    load_commands = subprocess.check_output(["otool", "-l", binary], text=True)
    version = re.search(r"\bminos (\d+)\.(\d+)", load_commands)
    assert version, "Missing minimum macOS version"
    return tuple(map(int, version.groups()))


contents = Path("build/Ichor.app/Contents")
editor = contents / "MacOS/ichor-editor"
helper = contents / "MacOS/ichor-speech"
info = contents / "Info.plist"
files = {path for path in contents.rglob("*") if path.is_file()}
tools = {contents / "MacOS" / name for name in ("ichor", "ichord")}
assert files in ({editor, helper, info}, {editor, helper, info} | tools)
if tools <= files:
    for tool in tools:
        assert tool.read_bytes() == (Path("build") / tool.name).read_bytes()
    player = Path("build/Ichor Player.app/Contents")
    player_info = player / "Info.plist"
    binary = player / "MacOS/ichor-player"
    assert {path for path in player.rglob("*") if path.is_file()} == {binary, player_info}
    assert binary.read_bytes() == Path("build/ichor-player").read_bytes()
    metadata = plistlib.loads(player_info.read_bytes())
    assert metadata["CFBundleExecutable"] == binary.name
    assert metadata["CFBundleIdentifier"] == "org.ichor.player"
    assert not any(key.endswith("UsageDescription") for key in metadata)
assert editor.read_bytes() == Path("build/ichor-editor").read_bytes()
assert minimum_os(helper) <= minimum_os(editor), "Helper requires a newer macOS than the editor"
app = plistlib.loads(info.read_bytes())
binary = helper.read_bytes()
start = binary.index(b"<?xml")
embedded = plistlib.loads(binary[start:binary.index(b"</plist>", start) + len(b"</plist>")])
assert app["CFBundleExecutable"] == editor.name
assert embedded["CFBundleExecutable"] == helper.name
for key in ("NSMicrophoneUsageDescription", "NSSpeechRecognitionUsageDescription"):
    assert app[key].strip() and app[key] == embedded[key]
print("Speech helper supports the editor deployment target and carries both usage descriptions.")
