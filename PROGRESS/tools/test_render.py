"""Regression checks for the documentation inventory renderer."""
import json
from pathlib import Path
import tempfile
import unittest

from contract_definitions import inventory
from implementation import mappings, surface_routes


ROOT = Path(__file__).resolve().parents[2]


class SurfaceTests(unittest.TestCase):
    def routes(self, mapping, surfaces=None, gap="Needs host check."):
        row = {"group": "CAP-A", "kind": "contracted", "contract_ids": ["A-001"]}
        if surfaces is not None:
            row["surfaces"] = surfaces
        data = {"groups": [{"id": "CAP-A", "surfaces": ["backend", "CLI", "GUI"]}],
                "capabilities": [row]}
        ledger = (f"## CAP-A\n| A-001 | {mapping} | [engine/a.blood](../engine/a.blood) | "
                  f"[some test](../engine/a_tests.blood) | {gap} |")
        return surface_routes(data, mappings(ledger, [row]))["A-001"]

    def test_named_test_does_not_cover_other_surfaces_implicitly(self):
        self.assertEqual(self.routes("recorded (backend, CLI)"),
                         {"backend": True, "CLI": True, "GUI": False})
        self.assertEqual(self.routes("pending"), {"backend": False, "CLI": False, "GUI": False})
        self.assertEqual(self.routes("recorded", ["GUI"]), {"GUI": True})
        self.assertEqual(self.routes("recorded", []), {})

    def test_rejects_ambiguous_scope_and_untested_promotions(self):
        for state, scope in [("recorded", None), ("pending (GUI)", None), ("verified", None),
                             ("recorded (GUI)", ["backend"]), ("recorded (CLI, CLI)", None),
                             ("recorded", ["editor"])]:
            with self.subTest(state=state, scope=scope), self.assertRaises(ValueError):
                self.routes(state, scope)

    def test_related_files_cannot_expand_scope_or_replace_the_primary_test(self):
        link = "[backend, CLI · process case](../integration/a_tests.blood)"
        self.assertEqual(self.routes("recorded (GUI)", gap=link),
                         {"backend": False, "CLI": False, "GUI": True})
        for mapping, scope, note in [("recorded (CLI)", None, link), ("recorded", ["GUI"], link),
                                     ("pending", None, link + link), ("pending", None, link.replace("_tests", ""))]:
            with self.subTest(note=note), self.assertRaises(ValueError):
                self.routes(mapping, scope, note)


class DefinitionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.docs = self.root / "docs/architecture"
        (self.docs / "tooling").mkdir(parents=True)

    def test_service_ids_and_indented_bullets_exclude_indexes_probes_and_linked_prose(self):
        service = "| UI | `SVC-UI-001`: Fresh press. |"
        item = "- `AG-DEBUG-001` [case](case.md)\n  second line\n\n  final paragraph"
        (self.docs / "service-contracts.md").write_text(service, encoding="utf-8")
        (self.docs / "tooling/check.md").write_text(
            item + "\n\nOutside the item.\n- B-01 Toolchain", encoding="utf-8")
        (self.docs / "tooling/agent-contract-map.md").write_text("| AG-DEBUG-001 | index |", encoding="utf-8")
        (self.root / "docs/other.md").write_text("- OTHER-001 ignored", encoding="utf-8")
        linked = self.docs / "tooling/case.md"
        linked.write_text("See AG-DEBUG-001.", encoding="utf-8")
        expected = {
            "SVC-UI-001": [("docs/architecture/service-contracts.md", service)],
            "AG-DEBUG-001": [("docs/architecture/tooling/check.md", item)],
        }
        self.assertEqual(inventory(self.root), expected)
        linked.write_text("New steps.", encoding="utf-8")
        self.assertEqual(inventory(self.root), expected)

    def test_missing_and_duplicate_definitions_fail(self):
        with self.assertRaisesRegex(ValueError, "no canonical definitions"):
            inventory(self.root)
        for name in ("a.md", "b.md"):
            (self.docs / name).write_text("- `TEST-001`: same ID.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate canonical contract: TEST-001"):
            inventory(self.root)

    def test_symlinks_and_oversized_sources_fail(self):
        source = self.root / "input.md"
        source.write_text("- `TEST-001`: outside the canonical tree.\n", encoding="utf-8")
        link = self.docs / "source.md"
        link.symlink_to(source)
        with self.assertRaisesRegex(ValueError, "not a symlink"):
            inventory(self.root)
        link.unlink()
        link.write_bytes(b"x" * (1024 * 1024 + 1))
        with self.assertRaisesRegex(ValueError, "exceeds 1 MiB"):
            inventory(self.root)

    def test_registry_matches_every_owner_and_all_sound_milestones(self):
        rows = json.loads((ROOT / "PROGRESS/capabilities.json").read_text(encoding="utf-8"))["capabilities"]
        definitions = inventory(ROOT)
        self.assertCountEqual([(key, owner) for key, entries in definitions.items() for owner, _ in entries],
                              [(key, row["contract_source"]) for row in rows for key in row["contract_ids"]])
        owner = "docs/architecture/tooling/sound-design/checks.md"
        sound = [(row["id"], row["group"], row["kind"], row.get("contract_source"),
                  row["contract_ids"], row["primary_milestone"]) for row in rows
                 if row["group"] == "CAP-SOUND" or row["id"].startswith("CAP-SOUND-")
                 or row.get("contract_source") == owner or any(key.startswith("SOUND-") for key in row["contract_ids"])]
        self.assertCountEqual(sound, [
            (f"CAP-SOUND-{i:03d}", "CAP-SOUND", "contracted", owner, [f"SOUND-{i:03d}"], stage)
            for i, stage in enumerate(("M4", "M6", "M5", "M5", "M6", "M7"), 1)
        ])
