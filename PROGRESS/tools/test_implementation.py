"""Reference validation and inventory joins, without compiling or running engine tests."""
import json
from pathlib import Path
import tempfile
import unittest

from implementation import check_files, mappings


ROOT = Path(__file__).resolve().parents[2]
PROGRESS = ROOT / "PROGRESS"


class ImplementationTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((PROGRESS / "capabilities.json").read_text(encoding="utf-8"))
        self.rows = self.registry["capabilities"]
        self.document = (PROGRESS / "implementation.md").read_text(encoding="utf-8")
        self.shared = next(line for line in self.document.splitlines() if line.startswith("| ECS-CHANGE-001,"))

    def test_each_owner_has_one_checked_mapping_and_matrix_link(self):
        entries = mappings(self.document, self.rows)
        check_files(ROOT, entries)
        self.assertEqual(len(entries), self.registry["expected_contract_count"])
        matrix = (PROGRESS / "matrix.md").read_text(encoding="utf-8")
        self.assertNotIn("No implementation or verification evidence exists", matrix)
        self.assertEqual({entry[0] for entry in entries.values()}, {"recorded", "pending"})
        for row in self.rows:
            if row["kind"] != "contracted":
                self.assertNotIn(row["id"], entries)
                continue
            key, = row["contract_ids"]
            state, *_ = entries[key]
            link = f"[{state}](implementation.md#{row['group'].lower()})"
            self.assertIn(f"| {row['id']} | [{key}](../{row['contract_source']}) | {row['primary_milestone']} | {link} |", matrix)

    def test_shared_rows_cannot_hide_duplicates_missing_ids_or_wrong_groups(self):
        for replacement in ("", self.shared + "\n" + self.shared,
                            self.shared.replace("ECS-MUT-002", "ECS-CHANGE-001"),
                            self.shared.replace("ECS-MUT-002", "GAP-PHYS-HAIR"),
                            self.shared.replace("ECS-MUT-002", "AG-EDIT-001")):
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                mappings(self.document.replace(self.shared, replacement), self.rows)

    def test_no_promotions_blank_gaps_or_invalid_sources(self):
        for replacement in (self.shared.replace("recorded", "verified"),
                            self.shared.rsplit("|", 2)[0] + "|  |",
                            self.shared.replace("ecs/transform.blood", "ecs/world_tests.blood"),
                            self.shared.replace("engine/ecs/transform.blood", "tools/agent-bench/bench.py"),
                            self.shared.replace("../engine/ecs/transform", "../../engine/ecs/transform"),
                            self.shared.replace("engine/ecs/world_tests.blood", "engine/ecs/world.blood")):
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                mappings(self.document.replace(self.shared, replacement), self.rows)

    def test_missing_files_and_stale_or_ambiguous_test_declarations_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "module.blood").write_text("namespace engine", encoding="utf-8")
            case = root / "module_tests.blood"
            entry = {"ECS-MUT-002": ("pending", "module.blood", "case", case.name)}
            with self.assertRaisesRegex(ValueError, "missing local file"):
                check_files(root, entry)
            for body in ('// test "case" {}', 'test "case extended" {}', 'test "case" {}\ntest "case" {}'):
                case.write_text(body, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "missing or ambiguous test"):
                    check_files(root, entry)
            case.write_text('test "case" {}', encoding="utf-8")
            check_files(root, entry)

    def test_a_process_case_must_name_the_method_in_the_linked_file(self):
        entries = mappings(self.document, self.rows)
        state, path, name, case = entries["SES-RETRY-006"]
        self.assertEqual(case, "tests/ipc/check.py")
        with self.assertRaisesRegex(ValueError, "missing or ambiguous test"):
            check_files(ROOT, {"SES-RETRY-006": (state, path, name, "tests/presets/check.py")})


if __name__ == "__main__":
    unittest.main()
