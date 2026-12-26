"""Checks for the matrix's editor references. No editor, permissions or runtime implied."""
from graphlib import TopologicalSorter
import hashlib
import json
from pathlib import Path
import re
import runpy
import tempfile
import unittest

from design import catalog, design_index, studio_links
import media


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

    def test_workspace_import_is_independent_of_the_first_catalog(self):
        items = catalog(ROOT / "docs/design")
        records = {r["id"]: r for r in self.data["design_references"]}
        for family, numbers in [("UI", range(60, 114)), ("UX", range(38, 96))]:
            for n in numbers:
                self.assertIn(f"{family}-{n:03}", items)
        self.assertNotEqual(items["38"][1], items["UX-038"][1])
        for n in ("093", "094"):
            self.assertEqual(items["UI-" + n][1], [])
            self.assertTrue(items["UX-" + n][1])
            self.assertFalse(records["UI-" + n]["related"])
        for a, b in [("UI-071", "UI-100"), ("UI-096", "UI-103")]:
            self.assertEqual(items[a][1][0], items[b][1][0])
            self.assertNotEqual(items[a][1][1], items[b][1][1])
        self.assertEqual(records["UI-096"]["basis"], "Evidence pending")
        for key, revision in [("UX-043", "v2"), ("UX-089", "v3")]:
            self.assertIn("GUI-LAYOUT-014", records[key]["related"])
            self.assertTrue(items[key][1][0].endswith("-" + revision + ".mp4"))
        for n in [44, 50, 54, 55, 62, 77, 79, 81, 89]:
            self.assertIn("/alternatives/", items[f"UX-{n:03}"][1][1])

    def test_v3_source_is_intact_and_only_explicit_pairs_link_both_ways(self):
        directory = ROOT / "docs/design"
        items = catalog(directory)
        ledger = (directory / "sea-glass-v3.md").read_text(encoding="utf-8")
        self.assertEqual(hashlib.sha256(ledger.encode()).hexdigest(),
                         "fbbf7c3aa2a1048165ac60ed664720703a1cc0eb01bbe1a96a74532698b875f5")
        pairs = studio_links(ledger, items)
        self.assertEqual(len([k for k in pairs if k.startswith("UI-")]), 35)
        self.assertEqual(pairs["UX-092"], ["UI-071", "UI-100", "UI-101"])
        self.assertEqual(pairs["UX-063"], ["UI-096", "UI-102", "UI-103"])
        self.assertEqual(pairs["UI-081"], ["UX-059"])
        self.assertEqual(pairs["UI-105"], ["UX-073"])
        self.assertNotIn("UI-093", pairs)
        self.assertNotIn("UX-043", pairs)
        _, lines = design_index(ROOT, self.data, self.gates)
        for key, others in pairs.items():
            row, = (line for line in lines if f'name="design-{key.lower()}"' in line)
            for other in others:
                self.assertIn(key, pairs[other])
                self.assertIn(f"[{other}](#design-{other.lower()})", row)
        for old, new in (("62 | UX-89", "63 | UX-89"), ("62 | UX-89", "62 | UX-43"),
                         ("0:08 | UX-81", "0:08 | UX-61"), ("0:08 | UX-81", "")):
            with self.subTest(old=old, new=new), self.assertRaisesRegex(ValueError, "v3"):
                studio_links(ledger.replace(old, new), items)

    def test_workspace_checks_join_design_authority_and_native_oracles(self):
        key = "D-EDITOR-WORKSPACES"
        stage = next(m for m in self.gates["milestones"] if m["id"] == "M6")
        self.assertIn(key, stage["decision_refs"])
        rows = {r["id"]: r for r in self.data["design_references"]}
        for check, refs in {
            "GUI-LAYOUT-001": ["UI-061", "UX-038", "UX-084"],
            "GUI-LAYOUT-005": ["UI-102", "UI-103", "UX-063", "UX-092"],
            "GUI-LAYOUT-006": ["R02", "S02", "UX-081"],
            "GUI-LAYOUT-014": ["UX-043", "UX-089"],
            "GUI-UX-006": ["UI-112", "UX-068"],
            "GUI-EVENT-006": ["UI-105", "UX-073", "UX-091"],
            "GUI-EVENT-009": ["S01", "UX-066"],
            "GUI-FOUND-001": ["UI-108", "UX-061"],
            "E2E-UI-004": ["UX-044", "UX-046", "UX-077"],
        }.items():
            self.assertIn(check, stage["candidate_contracts"])
            for ref in refs:
                with self.subTest(check=check, ref=ref):
                    self.assertEqual(rows[ref]["basis"], key)
                    self.assertIn(check, rows[ref]["related"])
        self.assertEqual(rows["UI-081"]["basis"], "Conflict")
        for ref in ("09", "21", "28", "40"):
            self.assertEqual(rows[ref]["basis"], "Explore")

    def test_approved_workspace_defaults_and_unillustrated_actions(self):
        rows = {r["id"]: r for r in self.data["design_references"]}
        for key, owner in (("UI-101", "GUI-LAYOUT-007"), ("UX-092", "GUI-LAYOUT-005"),
                           ("UX-058", "GUI-LAYOUT-006"), ("UX-093", "GUI-LAYOUT-005"),
                           ("UI-069", "GUI-LAYOUT-009"), ("UI-078", "GUI-LAYOUT-010"),
                           ("UX-055", "GUI-LAYOUT-007"), ("UX-045", "GUI-CMD-001")):
            with self.subTest(key=key):
                self.assertEqual(rows[key]["basis"], "D-EDITOR-WORKSPACES")
                self.assertIn(owner, rows[key]["related"])
        gaps = [set(r["related"]) for r in self.data["unillustrated"]
                if r["basis"] == "D-EDITOR-WORKSPACES"]
        for required in ({"GUI-LAYOUT-007", "GUI-LAYOUT-009", "GUI-LAYOUT-010"},
                         {"GUI-CMD-001", "GUI-LAYOUT-005", "GUI-LAYOUT-014", "GUI-UX-005"}):
            self.assertTrue(any(required <= gap for gap in gaps), required)

    def test_follow_references_and_job_review_have_distinct_scope(self):
        rows = {r["id"]: r for r in self.data["design_references"]}
        for key in ("S07", "UI-092", "UX-071"):
            self.assertEqual(rows[key]["basis"], "D-EDITOR-WORKSPACES")
            self.assertIn("GUI-EVENT-010", rows[key]["related"])
        review = {"AG-JOB-001", "AG-JOB-002", "SES-CONVERGE-012", "GUI-LAYOUT-005",
                  "GUI-EVENT-010", "GUI-EVENT-011", "GUI-UX-008"}
        self.assertTrue(any(r["basis"] == "D-EDITOR-WORKSPACES" and review <= set(r["related"])
                            for r in self.data["unillustrated"]))

    def test_editing_next_to_play_does_not_approve_live_propagation(self):
        rows = {r["id"]: r for r in self.data["design_references"]}
        for key in ("UI-091", "UX-075"):
            self.assertEqual(rows[key]["basis"], "Proposed")
            self.assertTrue({"GUI-EVENT-013", "GUI-UX-008", "SES-SCOPE-008", "E2E-RUN-005"}
                            <= set(rows[key]["related"]))
        for key in ("UX-046", "UX-064", "UX-073", "UX-091"):
            self.assertEqual(rows[key]["basis"], "D-EDITOR-WORKSPACES")
            self.assertIn("GUI-EVENT-006", rows[key]["related"])

    def test_clean_reopen_is_separate_from_unillustrated_draft_recovery(self):
        rows = {r["id"]: r for r in self.data["design_references"]}
        self.assertIn("GUI-LAYOUT-009", rows["UX-054"]["related"])
        self.assertNotIn("GUI-LAYOUT-013", rows["UX-054"]["related"])
        recovery = {"GUI-LAYOUT-009", "GUI-LAYOUT-011", "GUI-LAYOUT-012", "GUI-LAYOUT-013",
                    "GUI-EVENT-006", "GUI-EVENT-008", "GUI-UX-002", "SES-RETRY-006",
                    "SUPPORT-002", "MESH-WORKSPACE-001"}
        self.assertTrue(any(r["basis"] == "D-EDITOR-WORKSPACES" and
                            "draft-recovery.md#kill-and-reopen" in r["boundary"] and
                            recovery <= set(r["related"]) for r in self.data["unillustrated"]))

    def test_new_workspace_routes_check_the_primary_milestone(self):
        # Load the local generator without shadowing the standard queue module.
        journeys = runpy.run_path(str(ROOT / "PROGRESS/tools/queue.py"))["journeys"]
        stages = {row["id"]: row for row in self.gates["milestones"]}
        owners = {key: row for row in self.data["capabilities"] for key in row["contract_ids"]}
        for key, route in (("AG-JOB-001", "Follow and job results"),
                           ("SUPPORT-002", "Private draft recovery")):
            wrong = {**owners, key: {**owners[key], "primary_milestone": "M6"}}
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, f"{route} assigns {key}"):
                list(journeys(wrong, stages))

    def test_workspace_journey_keeps_independent_observations(self):
        queue = (ROOT / "PROGRESS/queue.md").read_text(encoding="utf-8")
        journey, = (line for line in queue.splitlines() if "[Personal workspaces and native windows]" in line)
        self.assertIn("(../docs/architecture/tooling/workspace-witnesses.md)", journey)
        self.assertRegex(journey, r"M3 SES-CONFLICT-005.*M6 GUI-LAYOUT-001–014.*E2E-UI-004.*M7")
        self.assertIn("GUI-UX-002/005/006/008", journey)
        self.assertIn("GUI-EVENT-006/008–011", journey)
        self.assertIn("GUI-CMD-001", journey)
        for route, checks in {
            "personal-layouts.md#compare-two-profiles": ("SES-REDACT-022", "GUI-LAYOUT-007/009/010/012"),
            "canvas-contract-map.md#job-results-without-interruption": ("AG-JOB-001/002", "GUI-EVENT-010/011"),
            "draft-recovery.md#kill-and-reopen": ("SES-RETRY-006", "GUI-LAYOUT-009/011–013"),
        }.items():
            row, = (line for line in queue.splitlines() if f"tooling/{route})" in line)
            for check in checks:
                self.assertIn(check, row)
        edges = {r["consumer"]: r["consumes"] for r in self.gates["integration_relations"]}
        cases = {
            "GUI-LAYOUT-014": ["GUI-LAYOUT-001", "GUI-LAYOUT-003", "GUI-LAYOUT-005"],
            "GUI-LAYOUT-010": ["GUI-LAYOUT-007", "GUI-LAYOUT-009", "GUI-LAYOUT-012"],
            "GUI-LAYOUT-012": ["GUI-EVENT-008", "SES-REDACT-022"],
            "GUI-LAYOUT-013": ["GUI-LAYOUT-009", "GUI-LAYOUT-011", "GUI-LAYOUT-012",
                               "GUI-EVENT-006", "GUI-EVENT-008", "SUPPORT-002"],
            "GUI-UX-002": ["GUI-LAYOUT-013", "GUI-EVENT-006"],
            "GUI-UX-005": ["GUI-CMD-001", "GUI-LAYOUT-005"],
            "GUI-UX-008": ["GUI-EVENT-010", "GUI-EVENT-011", "GUI-EVENT-013", "E2E-RUN-005"],
            "GUI-EVENT-010": ["GUI-LAYOUT-005", "GUI-EVENT-011", "SES-CONVERGE-012"],
            "GUI-EVENT-011": ["AG-JOB-001", "AG-JOB-002", "GUI-EVENT-001", "GUI-EVENT-008"],
            "GUI-EVENT-013": ["SES-SCOPE-008", "SES-RETRY-006"],
            "E2E-UI-004": ["GUI-LAYOUT-002", "GUI-LAYOUT-008", "GUI-LAYOUT-013", "RENDER-LIFETIME-001"],
            "GUI-FOUND-001": ["GUI-UX-005", "GUI-UX-006", "GUI-LAYOUT-009"],
            "GUI-EVENT-006": ["SES-CONFLICT-005", "SES-RETRY-006", "SES-REDACT-022"],
        }
        for owner in ("TERRAIN-003", "MESH-WORKSPACE-001", "SPRITE-003", "TEXTURE-003", "CINEMA-003"):
            cases[owner] = ["GUI-LAYOUT-002", "GUI-LAYOUT-003", "GUI-LAYOUT-013", "GUI-EVENT-006"]
        for owner, checks in cases.items():
            self.assertTrue(set(checks).issubset(edges[owner]), owner)
        # Limit cycle detection to observations reused by the workspace fixtures.
        pending, graph = list(cases), {}
        while pending:
            name = pending.pop()
            if name not in graph:
                graph[name] = edges.get(name, [])
                pending.extend(graph[name])
        TopologicalSorter(graph).prepare()

    def test_provenance_covers_originals_and_resolves_current_bytes(self):
        rows = media.inventory(ROOT)
        # Count only the immutable source editions. Future imports can add editions.
        originals = [r for r in rows if r["edition"].startswith(("#24 ", "d891aeb", "e1da37d"))]
        self.assertEqual(len(originals), 287)
        self.assertEqual(sum(int(r["bytes"]) for r in originals if r["routes"] != "diagram"), 455605357)
        media.validate(ROOT, rows)
        first = rows[0]
        for edit in ({"original": "../escape"}, {"routes": "UI-093"}, {"disposition": "alias"},
                     {"canonical": "../x.png"}, {"sha256": "0" * 64}, {"bytes": "0"}):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                media.validate(ROOT, [{**first, **edit}, *rows[1:]])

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
            directory = Path(scratch).resolve()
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


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.index = self.root / "README.md"
        self.ui = "ui-images/panes/ui-071-tabs-v3.jpg"
        self.ux = "ux-videos/panes/ux-038-split-v2.mp4"

    def asset(self, path):
        p = self.root / path
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(b"fixture")
        return p

    def row(self, key, path, note="Observe"):
        return (f"| [{key} Title]({path}) | {note} | "
                f"[scope](../../PROGRESS/matrix.md#design-{key.lower()}) |")

    def read(self, *rows):
        self.index.write_text("\n".join(rows), encoding="utf-8")
        return catalog(self.root)

    def test_independent_numbering_jpegs_and_scoped_shared_revision(self):
        self.asset(self.ui)
        self.asset(self.ux)
        legacy = "ui-images/38-input.png"
        other = "ui-images/alternatives/ui-100-row.jpeg"
        self.asset(legacy)
        self.asset(other)
        rows = [f"| [38 Mapping]({legacy}) | — |", self.row("UI-071", self.ui),
                self.row("UI-100", self.ui, f"Earlier [alternative]({other})"),
                self.row("UX-038", self.ux)]
        items = self.read(*rows)
        self.assertEqual(set(items), {"38", "UI-071", "UI-100", "UX-038"})
        self.assertEqual(items["UI-100"][1], [self.ui, other])
        self.assertEqual(items["UX-038"][1], [self.ux])
        with self.assertRaisesRegex(ValueError, "alias"):
            self.read(*rows[2:])
        for bad in (rows[1], self.row("UI-070", self.ui), self.row("UX-071", self.ui),
                    self.row("071", self.ui), self.row("UX-38", self.ux),
                    self.row("UX-039", self.ux).replace("#design-ux-039", "#design-38")):
            with self.subTest(row=bad), self.assertRaises(ValueError):
                self.read(*rows, bad)

    def test_import_names_are_provenance_only(self):
        for path in ("ui-images/060 - Two panes.png", "ui-images/UI images/ui-060-pane.png",
                     "ui-images/ui-061-wrong-prefix.png", "ui-images/060-two-panes.png"):
            asset = self.asset(path)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "invalid design asset"):
                self.read(self.row("UI-060", path))
            asset.unlink()
        normal = "ui-images/panes/ui-060-two-panes-v2.png"
        self.asset(normal)
        self.assertIn("UI-060", self.read(self.row("UI-060", normal)))

    def test_retirement_does_not_retire_independent_motion(self):
        retired = "| UI-093 Toolbar | Superseded by UI-102. | [scope](../../PROGRESS/matrix.md#design-ui-093) |"
        path = "ux-videos/ux-093-inspector.mp4"
        self.asset(path)
        motion = self.row("UX-093", path)
        self.assertEqual(self.read(retired, motion)["UI-093"][1], [])
        with self.assertRaisesRegex(ValueError, "retired"):
            self.read(self.row("UI-093", path), motion)
        with self.assertRaisesRegex(ValueError, "missing design asset"):
            self.read(retired.replace("093", "095"), motion)

    def test_assets_and_chapters_cannot_hide_or_escape(self):
        good = self.row("UI-071", self.ui)
        real = self.asset(self.ui)
        self.read(good)
        for bad in ("/" + self.ui, "../" + self.ui, self.ui.replace("panes/", "panes/../panes/"),
                    self.ui.replace("/", "%2f"), self.ui.replace("/", "\\"), self.ui + "#anchor"):
            with self.subTest(path=bad), self.assertRaises(ValueError):
                self.read(self.row("UI-071", bad))
        chapter = self.root / "catalog-panes.md"
        chapter.write_text(good, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unlinked"):
            self.read(good)
        route = "[Panes](catalog-panes.md)"
        self.read(route)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.read(route, good)
        orphan = self.asset("ui-images/other.jpeg")
        with self.assertRaisesRegex(ValueError, "unlisted"):
            self.read(route)
        orphan.unlink()
        real.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "invalid design asset"):
            self.read(route)
        real.unlink()
        with self.assertRaisesRegex(ValueError, "invalid design asset"):
            self.read(route)
        real.symlink_to(chapter)
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.read(route)

    def test_rejects_fake_clip_pair_and_silent_variant(self):
        still = "ui-images/38-input.png"
        clip = "ux-videos/38-39-pair.mp4"
        self.asset(still)
        self.asset(clip)
        with self.assertRaisesRegex(ValueError, "invalid design asset"):
            self.read(f"| [38 Input]({still}) | [Invented]({clip}) |")
        self.asset(self.ux)
        with self.assertRaisesRegex(ValueError, "invalid design asset"):
            self.read(self.row("UX-038", self.ux, f"[alternative]({self.ux})"))
