import tempfile
import unittest
from pathlib import Path

from skill_runtime import SkillRuntime


class SkillRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "INDEX.md").write_text(
            "# Skills\n\n### demo-skill\n- **Purpose:** A test skill.\n",
            encoding="utf-8",
        )
        folder = self.root / "demo-skill"
        (folder / "references").mkdir(parents=True)
        (folder / "SKILL.md").write_text("# Demo manual\nUse the reference map.\n", encoding="utf-8")
        (folder / "references" / "guide.md").write_text("# Guide\nDetailed steps.\n", encoding="utf-8")
        self.runtime = SkillRuntime(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_catalogue_contains_only_id_and_description(self):
        self.assertEqual(self.runtime.catalogue_text(), "- demo-skill: A test skill.")

    def test_load_returns_the_single_skill_manual(self):
        result = self.runtime.execute({"operation": "load", "skill_id": "demo-skill"})
        self.assertTrue(result["ok"])
        self.assertIn("# Demo manual", result["content"])
        self.assertEqual(result["path"], "demo-skill/SKILL.md")

    def test_read_file_and_directory(self):
        result = self.runtime.execute({"operation": "read", "skill_id": "demo-skill", "path": "references/guide.md"})
        self.assertIn("Detailed steps", result["content"])
        listing = self.runtime.execute({"operation": "read", "skill_id": "demo-skill", "path": "references"})
        self.assertEqual(listing["entries"], [{"name": "guide.md", "type": "file"}])

    def test_rejects_unknown_skill(self):
        with self.assertRaisesRegex(ValueError, "Unknown skill"):
            self.runtime.execute({"operation": "load", "skill_id": "missing"})

    def test_rejects_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "escapes"):
            self.runtime.execute({"operation": "read", "skill_id": "demo-skill", "path": "../../INDEX.md"})

    def test_rejects_binary_or_unlisted_resource_type(self):
        (self.root / "demo-skill" / "references" / "asset.bin").write_bytes(b"\\x00")
        with self.assertRaisesRegex(ValueError, "Unsupported text resource"):
            self.runtime.execute({"operation": "read", "skill_id": "demo-skill", "path": "references/asset.bin"})


if __name__ == "__main__":
    unittest.main()
