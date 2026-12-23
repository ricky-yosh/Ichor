"""Exercise local file selection and publication through a running owner session."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


CLI = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build")).resolve() / "ichor"


class ImportAssets(unittest.TestCase):
    def command(self, *args, status=0):
        result = subprocess.run([CLI, *args], cwd=self.root, stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, status, result.stderr)
        if args[0] == "import":
            self.assertNotIn(str(self.root), result.stdout + result.stderr)
            self.assertNotIn(".grant", result.stdout + result.stderr)
        return result.stderr if status else result.stdout

    def rpc(self, method, **params):
        payload = dict(project_id=self.project.name, **params)
        return json.loads(self.command("--endpoint", self.endpoint, "--json", method, json.dumps(payload)))["result"]

    def select(self, file, *flags, kind="texture", asset="sky", approved=True, status=0):
        consent = ["--distribute"] if approved else []
        return json.loads(self.command("import", self.project, "--json", "--file", file,
                                       "--kind", kind, "--id", asset, "--license", "CC0",
                                       "--notice", "Studio", *consent, *flags, status=status))

    def test_import_and_publish(self):
        tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / "Art Studio"
        self.addCleanup(subprocess.run, [CLI, "close", self.project], capture_output=True, timeout=15)
        self.command("new", self.project, "--headless")
        self.command("close", self.project)
        art = self.root / "images"
        art.mkdir()
        sky = art / "sky.ppm"
        sky.write_bytes(b"P6 1 1 255 sky")
        startup = json.loads(self.command("open", self.project, "--headless", "--json",
                                          "--asset-root", art, "--asset-file", "sky=sky.ppm"))
        self.assertFalse(startup["trusted_source"])
        self.endpoint = startup["endpoint"]
        before = self.rpc("content.pin")

        link = art / "link.ppm"
        link.symlink_to(sky)
        self.assertEqual(self.select(link, status=2)["code"], "asset.reapprove")
        self.assertEqual(self.select(sky, "--path", "../sky.ppm", status=2)["code"], "asset.path")
        self.assertEqual(self.select(sky, approved=False, status=2)["code"], "asset.rights")
        self.assertEqual(self.select(sky, kind="mesh", status=2)["code"], "asset.kind")
        huge = art / "huge.ppm"
        huge.write_bytes(b"\xff" * 265000)
        self.assertEqual(self.select(huge, status=2)["code"], "cli.invalid_params")
        self.assertEqual(self.rpc("content.pin"), before)

        saved = self.select("images/sky.ppm")
        self.assertFalse(saved["published"])
        self.assertEqual(saved["source_hash"], hashlib.sha256(sky.read_bytes()).hexdigest())
        self.assertEqual(self.rpc("content.pin")["content_generation"], before["content_generation"])
        self.assertEqual(self.select(sky, "--expected-revision", "0", status=3)["code"], "content.revision")
        sky.write_bytes(b"P6 1 1 255 new")
        self.command("rescan", self.project)
        changed = self.rpc("content.pin")
        self.assertEqual(changed["revision"], saved["revision"] + 1)
        self.assertEqual(self.rpc("asset.inspect", asset_id="sky")["source"]["path"], "sky.ppm")

        published = self.select(sky, "--publish", "--path", "tiles/day.ppm", "--flip-y",
                                "--expected-revision", str(changed["revision"]), "--generator", "palette",
                                "--version", "1", "--input", "swatch", "--settings", "1x1", "--seed", "7")
        self.assertTrue(published["published"])
        generation = published["content_generation"]
        product = self.rpc("content.resolve", asset_id="sky", kind="texture", content_generation=generation)
        self.assertTrue(product["recipe"]["flip_y"])
        self.assertEqual(hashlib.sha256(bytes(product["data"])).hexdigest(), product["product_hash"])
        record = self.rpc("asset.inspect", asset_id="sky")
        self.assertEqual(record["source"]["origin"]["output_digest"], record["source_hash"])
        self.assertEqual(record["source"]["path"], "tiles/day.ppm")

        material = art / "wall.material"
        material.write_text(json.dumps(dict(format="material", version=2, objects=[
            dict(object_id="wall", assets=[dict(asset_id="missing", kind="texture")])])))
        error = self.select(material, "--publish", kind="material", asset="wall", status=1)
        self.assertEqual(error["code"], "scan.missing")
        self.assertEqual(error["details"]["asset_id"], "wall")
        self.assertEqual(error["details"]["detail"], "missing")
        self.assertEqual(error["imported_revision"], published["revision"] + 1)
        self.assertEqual(self.rpc("content.pin")["content_generation"], generation)


if __name__ == "__main__":
    unittest.main()
