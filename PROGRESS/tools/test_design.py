"""Checks for the matrix's editor references. No editor, permissions or runtime implied."""
import json
from pathlib import Path
import re
import tempfile
import unittest

from design import catalog, design_index


ROOT = Path(__file__).resolve().parents[2]


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "PROGRESS/capabilities.json").read_text(encoding="utf-8"))
        self.gates = json.loads((ROOT / "PROGRESS/gates.json").read_text(encoding="utf-8"))

    def test_every_queue_item_links_its_own_matrix_row_once(self):
        matrix = (ROOT / "PROGRESS/matrix.md").read_text(encoding="utf-8")
        queue = (ROOT / "PROGRESS/queue.md").read_text(encoding="utf-8")
        anchors = re.findall(r'^\| ((?:CAP|GAP)-[^ ]+) \| .*?name="([^"]+)"', matrix, re.M)
        links = re.findall(r'^\| (?:CAP-[^ ]+ \| )?((?:CAP|GAP)-[^ ]+) \| .*?\[matrix\]\(matrix.md#([^)]+)\)', queue, re.M)
        expected = [(r["id"], (r["contract_ids"] or [r["id"]])[0].lower()) for r in self.data["capabilities"]]
        self.assertCountEqual(anchors, expected)
        self.assertCountEqual(links, expected)

    def test_stable_ids_and_shared_clips(self):
        items = catalog(ROOT / "docs/design")
        for prefix, count in (("R", 3), ("S", 8), ("", 59)):
            for number in range(1, count + 1):
                self.assertIn(f"{prefix}{number:02}", items)
        for a, b in (("R01", "R02"), ("R03", "S01"), ("25", "26"), ("33", "34"),
                     ("44", "45"), ("50", "51")):
            self.assertEqual(items[a][1][-1], items[b][1][-1])
        links, lines = design_index(ROOT, self.data, self.gates)
        for record in self.data["design_references"]:
            key = record["id"]
            state, = (line for line in lines if f'name="design-{key.lower()}"' in line)
            for media in items[key][1]:
                self.assertIn(f"(../docs/design/{media})", state)
            for owner in record["related"]:
                self.assertIn(f"(#{owner.lower()})", state)
                self.assertIn(f"[{key}](#design-{key.lower()})", links[owner])

    def test_approved_authoring_routes_from_source_to_editor(self):
        families = {"11": "TERRAIN", "18": "MESH", "19": "SPRITE", "20": "TEXTURE", "29": "CINEMA"}
        approved = {r["id"]: r["related"] for r in self.data["design_references"]
                    if r["basis"] == "D-ASSET-AUTHORING"}
        self.assertEqual(set(approved), set(families) | {"S05"})
        groups = {g["id"]: g["surfaces"] for g in self.data["groups"]}
        rows = {k: r for r in self.data["capabilities"] for k in r["contract_ids"]}
        consumes = {r["consumer"]: r["consumes"] for r in self.gates["integration_relations"]}
        queue = (ROOT / "PROGRESS/queue.md").read_text(encoding="utf-8")
        routes = queue.split("## Cross-stage journeys")[1].split("## Contracted work")[0]
        for design, family in families.items():
            source, runtime, editor = [f"{family}-00{i}" for i in range(1, 4)]
            with self.subTest(design=design):
                for key, stage, surfaces in ((source, "M4", ["backend", "CLI"]),
                                             (runtime, "M5", ["backend"]), (editor, "M6", ["GUI"])):
                    self.assertIn(key, approved[design])
                    self.assertEqual(rows[key]["primary_milestone"], stage)
                    self.assertEqual(rows[key].get("surfaces", groups[rows[key]["group"]]), surfaces)
                self.assertTrue({"AUTHOR-001", "AUTHOR-002"}.issubset(consumes[source]))
                self.assertTrue({source, "E2E-RUN-005"}.issubset(consumes[runtime]))
                self.assertIn(runtime, consumes[editor])
                self.assertRegex(routes, f"{source}.*{runtime}.*{editor}")
        self.assertRegex(routes, r"MESH-002.*MESH-WORKSPACE-001 \(S05\).*MESH-003")
        switch = "MESH-WORKSPACE-001"
        self.assertIn(switch, approved["18"])
        self.assertIn(switch, approved["S05"])
        self.assertIn("MESH-003", approved["S05"])
        self.assertIn(switch, consumes["MESH-003"])
        self.assertIn("GUI-FOUND-001", consumes[switch])

    def test_no_unrouted_screens_implicit_approval_or_unknown_targets(self):
        records = self.data["design_references"]
        first = records.pop(0)
        with self.assertRaisesRegex(ValueError, "mismatched design IDs"):
            design_index(ROOT, self.data, self.gates)
        records.insert(0, first)
        records.append(first)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            design_index(ROOT, self.data, self.gates)
        records.pop()
        for edit in ({"basis": "P1.1"}, {"basis": "approved"}, {"related": ["GUI-UX-999"]},
                     {"related": ["GAP-ANIM-TOOLS"]}, {"verified": True}):
            records[0] = {**first, **edit}
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                design_index(ROOT, self.data, self.gates)

    def test_rejects_missing_swapped_or_unlisted_files(self):
        with tempfile.TemporaryDirectory() as scratch:
            directory = Path(scratch)
            (directory / "ui-images").mkdir()
            index = directory / "README.md"
            row = "| [01 Start](ui-images/01-start.png) | — |"
            index.write_text(row, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid design asset"):
                catalog(directory)
            (directory / "ui-images/01-start.png").write_bytes(b"fixture")
            index.write_text(row.replace("[01", "[02"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid design asset"):
                catalog(directory)
            index.write_text(row, encoding="utf-8")
            (directory / "ui-images/02-end.png").write_bytes(b"fixture")
            with self.assertRaisesRegex(ValueError, "unlisted design assets"):
                catalog(directory)
