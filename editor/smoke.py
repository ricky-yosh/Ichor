"""Exercise a disposable service, two real clients and the native offscreen host."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import tempfile


def audition(call):
    rights = {"license": "CC0", "attribution": "Ichor test tone", "reviewer": "test",
              "modify": True, "distribute": True}
    source = {"id": "tone", "revision": 1, "rights": rights,
              "notes": [{"id": "one", "start": 0, "length": 24, "pitch": 69}]}
    call("owner", "audio.save", {
        "source": source, "expected_revision": 0, "expected_generation": 0,
        "idempotency_key": "test-save",
    })
    call("owner", "audio.cook", {
        "id": "tone", "expected_revision": 1, "expected_generation": 0,
        "idempotency_key": "test-publish",
    })
    report = call("owner", "audio.audition", {
        "id": "tone", "expected_revision": 1, "generation": 1,
        "event": {"id": 1, "name": "tone"}, "idempotency_key": "test-render",
        "project_id": "p-demo", "project_revision": 0, "content_generation": "cg-1",
    })
    return report["job"]


def queue_capture(call, key):
    run = {
        "project_id": "p-demo", "expected_revision": 0, "content_generation": "cg-1",
        "genre": "roguelike", "seed": 101, "ticks": 16, "capture": True,
        "inputs": [{"tick": 1, "action": "right", "pressed": True}],
    }
    queued = call("owner", "job.submit", {
        "project_id": "p-demo", "revision": 0, "content_generation": "cg-1",
        "operation": "game.run", "idempotency_key": key, "input": run,
    })
    if queued["status"] != "queued":
        raise RuntimeError("Expected a queued capture")
    return queued["job_id"]


def run_editor(env):
    result = subprocess.run(
        ["blood", "test", "editor/host_tests.blood", "--engine", "native", "--show-output"],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900,
    )
    print(result.stdout, end="")
    result.check_returncode()
    case = env["ICHOR_EDITOR_CASE"]
    marker = "editor native" if case == "editor" else case
    if f"Ichor {marker} offscreen and IPC passed" not in result.stdout:
        raise RuntimeError("Missing native-host evidence")
    return result


def smoke(server, cli, screenshot, scenario, template):
    with tempfile.TemporaryDirectory(prefix="ichor-ui-", dir="/tmp") as work:
        root = Path(work).resolve()
        session = root / "run"
        profile = root / "home"
        profile.mkdir(mode=0o700)
        isolated = dict(os.environ, HOME=str(profile), XDG_CONFIG_HOME=str(profile / "config"))
        launch = [server, "--session", session, "--project", root / "test.project"]
        project_id = "Music Test" if scenario == "music" else "p-demo"
        if scenario == "project":
            project_id = "Starter Board"
            directory = root / project_id
            if cli.resolve().with_name("ichord") != server.resolve():
                raise ValueError("The project workflow uses the launcher's sibling ichord")
        if scenario == "music":
            launch += ["--project-id", project_id]
            (root / "private.ppm").write_bytes(b"P6 1 1 255 rgb")
        if scenario == "monitor":
            launch.append("--disposable")
        process = None

        def start():
            nonlocal process
            process = subprocess.Popen(launch, stdout=subprocess.PIPE, env=isolated)
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                if not selector.select(timeout=20) or process.stdout.readline() != b"ready\n":
                    raise RuntimeError("Local test session did not start")

        def call(writer, method, params, expected=0):
            result = subprocess.run(
                [cli, "--endpoint", session / f"{writer}.grant", "--json",
                 method, json.dumps(params)],
                timeout=30, env=isolated, stdout=subprocess.PIPE,
            )
            if result.returncode != expected:
                raise RuntimeError(f"{method} exited {result.returncode}, expected {expected}")
            return json.loads(result.stdout)["result"]

        try:
            if scenario != "project":
                start()
            scope = {"project_id": project_id, "scene_id": "scene-main"}
            env = dict(os.environ, ICHOR_EDITOR_SMOKE=work, BLOOD_NO_VERDICT_CACHE="1",
                       ICHOR_EDITOR_CASE=scenario, ICHOR_EDITOR_PROJECT=project_id)
            if scenario == "graphics":
                workspace = {"workspace_id": project_id}
                final = dict(workspace, preset="final", target_id="ichor-cpu-v1")
                initial = call("owner", "presentation.inspect", workspace)
                recipe = call("owner", "presentation.preview", final)["active"]
                if not recipe["recipe_digest"] or recipe["recipe_revision"] != 1:
                    raise RuntimeError("Missing reference shipping recipe")
                run_editor(dict(env, ICHOR_EDITOR_CASE="graphics-save"))
                saved = call("owner", "presentation.inspect", workspace)
                if (saved["source"] != "workspace" or saved["preference_revision"] != 1
                        or saved["saved"]["preset"] != "fast_preview"
                        or saved["requested"]["preset"] != "fast_preview"):
                    raise RuntimeError("CLI did not see the reviewed editor choice")
                call("owner", "server.stop", {})
                if process.wait(timeout=10):
                    raise RuntimeError("Session shutdown failed")
                process.stdout.close()
                start()
                if call("owner", "presentation.inspect", workspace) != saved:
                    raise RuntimeError("Workspace preference did not survive restart")
                trial = call("owner", "presentation.preview", final)
                if trial["source"] != "invocation" or trial["active"] != recipe:
                    raise RuntimeError("One-off CLI Final did not match the original shipping recipe")
                if call("owner", "presentation.inspect", workspace) != saved:
                    raise RuntimeError("One-off CLI Final overwrote the saved preference")
            if scenario == "editor":
                call("b", "edit.apply", {
                    **scope, "target": "project", "expected_revision": 0,
                    "content_generation": "cg-1", "idempotency_key": "cli-initial",
                    "commands": [{"op": "component.set", "object": {"object_id": "root"},
                                  "type": "Transform", "field": "position", "value": [2, 0, 0]}],
                })
            if scenario == "project":
                env.update(HOME=isolated["HOME"], XDG_CONFIG_HOME=isolated["XDG_CONFIG_HOME"],
                           ICHOR_EDITOR_CLI=str(cli.resolve()), ICHOR_EDITOR_TEMPLATE=template)
            if scenario == "monitor":
                job = audition(call)
                env["ICHOR_EDITOR_JOB"] = job["job_id"]
                env["ICHOR_EDITOR_HASH"] = job["artifact"]["hash"]
            if scenario == "capture":
                env["ICHOR_EDITOR_CANCEL"] = queue_capture(call, "early")
                env["ICHOR_EDITOR_JOB"] = queue_capture(call, "capture")
            result = run_editor(env)
            if scenario == "graphics":
                if call("owner", "presentation.preview", final)["active"] != recipe:
                    raise RuntimeError("The editor changed the shipping recipe")
                if (call("owner", "presentation.inspect", workspace) != saved
                        or call("b", "presentation.inspect", workspace) != initial):
                    raise RuntimeError("A preview changed the workspace or another profile")
            if scenario == "project":
                # The owner just ended the service using the editor. Verify
                # the package and saved run through a fresh trusted session.
                status = subprocess.run([cli, "open", directory, "--headless", "--trust-code", "--json"], check=True,
                                        stdout=subprocess.PIPE, timeout=20, env=isolated)
                session = Path(json.loads(status.stdout)["endpoint"]).parent
            scene = call("owner" if scenario in {"music", "project"} else "b", "session.snapshot", scope)
            revision, position = {
                "graphics": (0, [0, 0, 0]),
                "project": (0, [0, 0, 0]), "music": (1, [0, 0, 0]), "capture": (0, [0, 0, 0]), "editor": (2, [8, 0, 0]), "creator": (1, [0, 2, 0]), "monitor": (1, [3, 0, 0]),
            }[scenario]
            if scene["revision"] != revision or scene["objects"][0]["position"] != position:
                raise RuntimeError("CLI and editor snapshots disagree")
            if scenario == "monitor":
                after = call("owner", "job.get", {"job_id": job["job_id"]})
                if (after["status"] != job["status"] or after["freshness"] != "stale"
                        or after["artifact"]["hash"] != job["artifact"]["hash"]):
                    raise RuntimeError("CLI and editor job observations disagree")
            if scenario == "capture":
                cancelled = call("owner", "job.get", {"job_id": env["ICHOR_EDITOR_CANCEL"]}, expected=6)
                done = call("owner", "job.get", {"job_id": env["ICHOR_EDITOR_JOB"]})
                if cancelled["status"] != "cancelled" or cancelled["artifact"] is not None:
                    raise RuntimeError("Cancellation was not retained")
                if done["status"] != "succeeded" or done["artifact"]["hash"] not in result.stdout:
                    raise RuntimeError("CLI and editor capture digests disagree")
            if scenario == "music":
                cue = call("owner", "audio.read", {"id": "credits"})
                route = call("owner", "audio.binding", {"event": "victory"})
                if scene["objects"][0]["asset_id"] != "sky" or route["active"]["product_hash"] != cue["product_hash"]:
                    raise RuntimeError("CLI and editor content observations disagree")
            if scenario == "project":
                manifests = list((directory / ".ichor/exports").glob("*/manifest.json"))
                if len(manifests) != 1:
                    raise RuntimeError("Expected exactly one package")
                digest = hashlib.sha256(manifests[0].read_bytes()).hexdigest()
                if digest != manifests[0].parent.name or digest not in result.stdout:
                    raise RuntimeError("Package manifest does not match the editor receipt")
                if template != "starter":
                    def project_command(verb, *args):
                        return json.loads(subprocess.check_output([cli, verb, directory, *args, "--json"],
                                                                  timeout=45, env=isolated))

                    recording, = project_command("recordings")
                    rid = recording["recording_id"]
                    replay = project_command("replay", "--id", rid, "--tick", "1")
                    events = replay["moment"]["events"]
                    event_hash = hashlib.sha256(json.dumps(events, separators=(",", ":")).encode()).hexdigest()
                    proof = f'Ichor replay {rid} {replay["sha256"]} {replay["final_digest"]} {event_hash}'
                    if replay["verified_ticks"] != 1 or proof not in result.stdout:
                        raise RuntimeError("The CLI and editor disagree on the saved run or its events")
            if screenshot:
                shutil.copyfile(root / "editor.png", screenshot)
            if process is not None:
                call("owner", "server.stop", {})
                if process.wait(timeout=10):
                    raise RuntimeError("Session shutdown failed")
        finally:
            if scenario == "project" and directory.exists():
                subprocess.run([cli, "close", directory], stdout=subprocess.DEVNULL,
                               timeout=20, env=isolated, check=True)
            if process is not None and process.poll() is None:
                process.terminate()
                process.wait(timeout=10)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("cli", type=Path)
    parser.add_argument("--screenshot", type=Path)
    cases = parser.add_mutually_exclusive_group()
    cases.add_argument("--graphics", dest="scenario", action="store_const", const="graphics",
                       help="Verify editor preview pixels after restart and a one-off Final without a window")
    cases.add_argument("--creator", dest="scenario", action="store_const", const="creator",
                       help="Exercise replay events and private trials")
    cases.add_argument("--monitor", dest="scenario", action="store_const", const="monitor",
                       help="Exercise independent world and job reads on a development server")
    cases.add_argument("--capture", dest="scenario", action="store_const", const="capture",
                       help="Compare CLI and editor capture jobs on a release server")
    cases.add_argument("--music", dest="scenario", action="store_const", const="music",
                       help="Import and assign a texture, publish a cue and compare the verified mix")
    cases.add_argument("--project", dest="scenario", action="store_const", const="project",
                       help="Build the generated starter, package it and drive an isolated scene")
    parser.add_argument("--template", choices=("starter", "2d", "3d", "roguelike", "shooter"),
                        help="Choose the generated project and verify game HUD and rewind for v2")
    options = parser.parse_args()
    if options.screenshot and options.scenario == "graphics":
        parser.error("--graphics has no window to capture")
    if options.template and options.scenario != "project":
        parser.error("--template requires --project")
    smoke(options.server.resolve(), options.cli.resolve(), options.screenshot,
          options.scenario or "editor", options.template or "starter")
