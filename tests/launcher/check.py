"""Exercise the installed CLI, service and persistent project as one user."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))


class Launcher(unittest.TestCase):
    def command(self, *args, status=0):
        call = subprocess.run([BIN / "ichor", *args], capture_output=True, text=True, timeout=30)
        self.assertEqual(call.returncode, status, call.stderr or call.stdout[:256])
        return call.stdout

    def endpoint(self, directory):
        rows = self.command("status", directory).splitlines()
        return Path(next(row.removeprefix("Endpoint ") for row in rows if row.startswith("Endpoint ")))

    def rpc(self, method, params):
        doc = self.command("--endpoint", self.grant, "--json", method, json.dumps(params))
        return json.loads(doc)["result"]

    def test_create_edit_reopen(self):
        tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        project = Path(tmp.name).resolve() / "Lantern Studio"
        self.addCleanup(subprocess.run, [BIN / "ichor", "close", project], capture_output=True, timeout=10)
        self.command("new", project, "--json", status=2)
        connection = json.loads(self.command("new", project, "--headless", "--json"))
        self.assertTrue((project / "src/game.blood").is_file())
        self.grant = self.endpoint(project)
        self.assertEqual(connection, dict(project_id=project.name, scene_id="scene-main",
                                         endpoint=str(self.grant), trusted_source=True))
        self.assertEqual(json.loads(self.command("status", project, "--json")), connection)
        info = self.rpc("session.info", {})
        self.assertEqual(info["project_id"], project.name)
        self.assertRegex(info["project_lineage"], r"^[0-9a-f]{64}$")
        self.assertTrue(info["trusted_source"])
        self.command("new", project, "--headless", status=5)

        # A copied locator must not grant shutdown of a different project.
        other = project.parent / "Other" / ".ichor"
        other.mkdir(parents=True, mode=0o700)
        (other / "project.db").touch(mode=0o600)
        locator = (project / ".ichor/local-session").read_text()
        self.assertRegex(locator, r"^[0-9a-f]{32}$")
        (other / "local-session").write_text(locator)
        self.command("close", other.parent, status=5)

        scope = dict(project_id=project.name, scene_id=info["scene_id"])
        self.rpc("edit.apply", dict(scope, target="project", expected_revision=0,
            content_generation=info["content_generation"], idempotency_key="rename",
            commands=[dict(op="entity.rename", object=dict(object_id="root"), name="Door")]))
        self.command("close", project)
        reopened = json.loads(self.command("open", project, "--headless", "--json"))
        previous, self.grant = self.grant, self.endpoint(project)
        self.assertEqual(reopened, dict(connection, endpoint=str(self.grant), trusted_source=False))
        self.assertNotEqual(previous, self.grant)
        self.assertFalse(self.rpc("session.info", {})["trusted_source"])
        self.command("open", project, "--headless", "--trust-code", status=5)
        state = self.rpc("session.snapshot", scope)
        self.assertEqual((state["revision"], state["objects"][0]["name"]), (1, "Door"))

        target = dict(project_id=project.name, expected_revision=state["revision"],
                      content_generation=state["content_generation"])
        fixture = self.rpc("physics.inspect", dict(target, fixture_id="2d-joints-v1"))
        self.assertTrue(fixture["manifest"]["scene_hash"])
        page = self.rpc("control.discover", dict(catalog="verification", ids=["game.run"]))
        pins = page["entries"][0]["pins"]
        game = self.rpc("game.run", dict(target, genre="roguelike", seed=41, ticks=1))
        for field in ("build_revision", "backend_revision", "content_generation", "project_id"):
            self.assertEqual(pins[field], game["recording"]["manifest"][field])
        self.command("close", project)
        self.command("status", project, status=5)

        moved = project.rename(project.parent / "Moved")
        self.addCleanup(subprocess.run, [BIN / "ichor", "close", moved], capture_output=True, timeout=10)
        self.command("open", moved, "--headless")
        self.grant = self.endpoint(moved)
        relocated = self.rpc("session.info", {})
        self.assertEqual(relocated["project_id"], project.name)
        self.assertEqual(relocated["project_lineage"], info["project_lineage"])
        self.assertNotEqual(relocated["database_identity"], info["database_identity"])


if __name__ == "__main__":
    unittest.main()
