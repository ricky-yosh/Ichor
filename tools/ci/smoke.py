"""Exercise extracted release tools from a private directory with no Ichor checkout."""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time


# Use the system frameworks via the same Xcode tools required for Blood.
# No screenshots, window titles or information about other processes leave the probe.
WINDOW_PROBE = """
import Foundation
import CoreGraphics
import Metal

guard let session = CGSessionCopyCurrentDictionary() as? [String: Any],
      session[kCGSessionOnConsoleKey as String] as? Bool == true,
      session[kCGSessionLoginDoneKey as String] as? Bool == true,
      session[kCGSessionUserIDKey as String] as? UInt32 == getuid(),
      CGDisplayIsActive(CGMainDisplayID()) != 0 else { print("no-console"); exit(0) }
guard MTLCreateSystemDefaultDevice() != nil else { print("no-metal"); exit(0) }
guard let pid = Int32(CommandLine.arguments[1]), pid > 0 else { print("ready"); exit(0) }
let options: CGWindowListOption = [.optionOnScreenOnly, .excludeDesktopElements]
for _ in 0..<100 {
    if let windows = CGWindowListCopyWindowInfo(options, kCGNullWindowID) as? [[String: Any]],
       windows.contains(where: { row in
           row[kCGWindowOwnerPID as String] as? Int32 == pid && row[kCGWindowLayer as String] as? Int == 0
       }) { print("window"); exit(0) }
    Thread.sleep(forTimeInterval: 0.1)
}
exit(1)
"""


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


WINDOWS_OBSERVED = "editor and installed player windows observed"


def receipt(desktop, windows):
    """One receipt format for the smoke runner and the release gate."""
    if desktop:
        require(windows in (WINDOWS_OBSERVED, "not run (no-console)", "not run (no-metal)"),
                "unexpected desktop result")
    else:
        require(windows == "not run", "unexpected Linux window claim")
    return dict(service="new, session.info, close, reopen", examples=["roguelike", "shooter"],
                starter="build, exit tick 8, package, verify, install, play, resume",
                desktop="bundled CLI and service, editor and player help, speech argument check"
                if desktop else "not packaged", windows=windows, manual_qa="not run")


class Smoke:
    def __init__(self, base):
        self.base = base
        home, work = base / "home", base / "work"
        home.mkdir()
        work.mkdir()
        # Avoid inherited Ichor, Blood, runner credentials and checkout-specific settings.
        env = dict(HOME=str(home), TMPDIR=str(base), PATH=os.environ["PATH"])
        if "RUNNER_TRACKING_ID" in os.environ:  # Keep detached services eligible for runner cleanup.
            env["RUNNER_TRACKING_ID"] = os.environ["RUNNER_TRACKING_ID"]
        self.options = dict(cwd=work, env=env, stdin=subprocess.DEVNULL)

    def command(self, step, *argv, timeout=30, status=0):
        # Never forward subprocess errors, argv (may include grants) or raw diagnostics.
        try:
            result = subprocess.run(argv, **self.options, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"{step} timed out") from None
        except OSError:
            raise RuntimeError(f"{step} could not start") from None
        require(result.returncode == status, f"{step} failed (exit {result.returncode})")
        return result.stdout.decode() if result.stdout else result.stderr.decode()

    @contextmanager
    def session(self, tool, project, verb, *args):
        endpoint = None
        try:
            connection = json.loads(self.command(verb, tool, verb, project, "--headless", "--json", *args))
            endpoint = Path(connection["endpoint"])
            status = self.command("status", tool, "status", project, "--json")
            require(connection == json.loads(status), "launcher and service status disagree")
            info = self.command("session.info", tool, "--endpoint", endpoint, "--json", "session.info", "{}")
            reply = json.loads(info)
            require((reply["operation"], reply["jsonrpc"], reply["id"]) == ("session.info", "2.0", 1)
                    and "error" not in reply, "invalid session.info response")
            session = reply["result"]
            require(session["project_id"] == connection["project_id"] == project.name
                    and session["scene_id"] == connection["scene_id"] == "scene-main"
                    and session["trusted_source"] is (verb == "new")
                    and connection["trusted_source"] is session["trusted_source"], "wrong project or code access")
            yield endpoint
        finally:
            # new/open detach ichord. Close even if validation or a subsequent command failed.
            if endpoint or (project / ".ichor/local-session").exists():
                try:
                    self.command("close", tool, "close", project, timeout=15)
                except RuntimeError:
                    # The launcher can lose its locator. Try the original owner grant
                    # directly, but still fail verification of the broken close command.
                    if endpoint and endpoint.exists():
                        self.command("server.stop", tool, "--endpoint", endpoint, "--json",
                                     "server.stop", "{}", timeout=10)
                    raise
                deadline = time.monotonic() + 5
                while endpoint and endpoint.exists() and time.monotonic() < deadline:
                    time.sleep(0.05)
                require(not endpoint or not endpoint.exists(), "service did not revoke its grant")

    def examples(self, tool):
        # Same routes as tests/launcher/workflow.py, without a build/ or fixture tree.
        for template, dimension, keys, expected in (
            ("roguelike", 2, "dddddddde.", "Floor 2/3"),
            ("shooter", 3, "f.wwwddtf.", "Ridge secured!"),
        ):
            project = self.base / template
            with self.session(tool, project, "new", "--template", template):
                descriptor = json.loads((project / "module.json").read_bytes())
                require(descriptor["game"]["dimension"] == dimension, f"wrong {template} dimension")
                self.command(f"build {template}", tool, "build", project, timeout=180)
                output = self.command(f"play {template}", tool, "play", project, "--actions", keys)
                require("Tick 10 " in output and expected in output, f"unexpected {template} outcome")

    def starter(self, cli, reopen):
        project = self.base / "Maze Studio"
        tool = cli / "ichor"
        with self.session(tool, project, "new") as first:
            self.command("build starter", tool, "build", project, timeout=180)
            output = self.command("play starter", tool, "play", project, "--actions", "ddwwdddd")
            tick = re.search(r"^Tick 8 .*Position (.*)$", output, re.MULTILINE)
            require(tick and json.loads(tick[1]) == [6, -2, 0] and "Exit reached!" in output,
                    "starter missed the exit")
            receipt = self.command("package", tool, "package", project, "--license", "Apache-2.0",
                                   "--notice", "Ichor disposable starter", timeout=180)
            match = re.search(r"^Package ([0-9a-f]{64})$", receipt, re.MULTILINE)
            require(match and "Active release build" in receipt, "invalid release receipt")
            digest = match[1]
        # From here on the installed runtime should work without the build toolchain.
        self.options["env"]["PATH"] = os.defpath
        with self.session(reopen, project, "open") as second:
            require(first != second, "reopen reused a grant")

        package = self.base / "package"
        (project / ".ichor/exports" / digest).rename(package)
        project.rename(self.base / "offline")
        manifest = (package / "manifest.json").read_bytes()
        require(hashlib.sha256(manifest).hexdigest() == digest, "manifest hash mismatch")
        installer = cli / "ichor-install"
        verified = json.loads(self.command("verify", installer, "verify", package, digest))
        require(verified == json.loads(manifest) and verified["build"]["profile"] == "release"
                and verified["build"]["project_id"] == project.name, "wrong release manifest")
        root = self.base / "installed"
        self.command("install", installer, "install", root, package, digest)
        package.rename(self.base / "offline-export")
        for actions, tick, position in (("[1,1,1]", 3, [2, 0, 0]), ("[-3]", 4, [2, -1, 0])):
            play = self.command("installed play", installer, "play", root, digest, "--actions", actions)
            state = json.loads(play)
            require(state["frame"]["tick"] == tick and state["position"] == position,
                    "installed starter play or save resume failed")
        return root, digest

    def probe(self, pid=0):
        return self.command("window probe", "/usr/bin/xcrun", "swift", "-e", WINDOW_PROBE,
                            str(pid), timeout=90).strip()

    def desktop(self, editor, player, root, digest):
        apps = ((editor / "ichor-editor", []), (player / "ichor-player", [root, digest]))
        for binary, _ in apps:
            help_text = self.command(binary.name, binary, "--help")
            require(binary.name in help_text, f"unexpected {binary.name} help")
        # No request for dictation or permissions. The helper must reject an empty invocation.
        self.command("speech helper", editor / "ichor-speech", status=1)
        capability = self.probe()
        if capability in ("no-console", "no-metal"):
            return f"not run ({capability})"
        require(capability == "ready", "invalid window probe response")
        for binary, args in apps:
            with subprocess.Popen([binary, *args], **self.options, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL) as process:
                try:
                    require(self.probe(process.pid) == "window" and process.poll() is None,
                            f"{binary.name} did not open a window")
                finally:
                    if process.poll() is None:
                        process.terminate()
                        try:
                            process.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            process.kill()
        return WINDOWS_OBSERVED


def run(cli: Path, editor: Path | None, player: Path | None) -> dict:
    """Take absolute paths to the CLI directory and, on macOS, both .app roots."""
    require((editor is None) == (player is None), "both desktop applications are required")
    require(all(p.is_absolute() for p in (cli, editor, player) if p), "expected absolute extraction paths")
    try:
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            smoke = Smoke(Path(tmp).resolve())
            smoke.examples(cli / "ichor")
            reopen = editor / "Contents/MacOS/ichor" if editor else cli / "ichor"
            root, digest = smoke.starter(cli, reopen)
            if editor and player:
                return receipt(True, smoke.desktop(reopen.parent, player / "Contents/MacOS", root, digest))
            return receipt(False, "not run")
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise RuntimeError(f"invalid smoke input or response ({type(error).__name__})") from None
