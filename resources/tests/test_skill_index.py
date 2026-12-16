import tempfile
import unittest
from pathlib import Path

from capabilities.filesystem_tools import FileAccess, SkillAccess
from capabilities.capability_tools import PrimeCapabilities
from core.tool_catalog import get_tool
from core.tool_registry import ToolRegistry


class SkillIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp.name)
        self.skills = self.workspace / "skills"
        self.skills.mkdir()
        index_lines = [
            "# PRIME Skill Index",
            "",
            "### animation-forge",
            "- **Purpose:** Motion design and animation recipes.",
            "- **Use when:** Adding motion.",
            "",
            "### brief2motion",
            "- **Purpose:** Build bespoke animated websites from briefs.",
            "- **Use when:** Creating a website.",
        ]
        (self.skills / "INDEX.md").write_text("\n".join(index_lines), encoding="utf-8")
        for name in ("animation-forge", "brief2motion"):
            folder = self.skills / name
            folder.mkdir()
            (folder / "QUICKSTART.md").write_text(f"# {name} quick start", encoding="utf-8")
            (folder / "SKILL.md").write_text(f"# {name}\nInstructions", encoding="utf-8")
        self.access = SkillAccess(self.workspace)

    def tearDown(self):
        self.temp.cleanup()

    def test_catalogue_is_derived_from_single_index(self):
        entries = self.access.catalogue()
        self.assertEqual([item["skill"] for item in entries], ["animation-forge", "brief2motion"])
        self.assertIn("bespoke animated websites", self.access.discover_skills("website")["skills"][0]["description"])

    def test_catalogue_does_not_enumerate_skill_directories(self):
        original_iterdir = Path.iterdir

        def forbidden_iterdir(_self):
            raise AssertionError("Catalogue must not enumerate skill folders.")

        Path.iterdir = forbidden_iterdir
        try:
            self.assertEqual(len(self.access.catalogue()), 2)
            self.assertIn("brief2motion", self.access.catalogue_text())
        finally:
            Path.iterdir = original_iterdir

    def test_generic_filesystem_tools_cannot_bulk_browse_skills(self):
        files = FileAccess(self.workspace)
        with self.assertRaises(PermissionError):
            files.list_directory("skills")
        with self.assertRaises(PermissionError):
            files.read_file("skills/INDEX.md")
        self.assertEqual(self.access.load_skill("brief2motion")["file"], "QUICKSTART.md")
        self.assertIn("quick start", self.access.load_skill("brief2motion")["content"])

    def test_recursive_project_search_skips_skill_tree(self):
        cap = PrimeCapabilities(self.workspace, self.workspace)
        results = cap.search_files("SKILL.md", ".")
        self.assertEqual(results["results"], [])

    def test_only_indexed_skill_can_be_loaded(self):
        self.assertEqual(self.access.load_skill("brief2motion")["file"], "QUICKSTART.md")
        self.assertIn("quick start", self.access.load_skill("brief2motion")["content"])
        hidden = self.skills / "unlisted"
        hidden.mkdir()
        (hidden / "SKILL.md").write_text("not indexed", encoding="utf-8")
        with self.assertRaises(FileNotFoundError):
            self.access.load_skill("unlisted")

    def test_live_library_has_exactly_eight_compact_core_skills(self):
        project_root = Path(__file__).resolve().parents[2]
        skills_root = project_root / "prime_workspace" / "skills"
        access = SkillAccess(project_root / "prime_workspace")
        entries = access.catalogue()
        self.assertEqual(len(entries), 8)
        self.assertEqual(len({entry["skill"] for entry in entries}), 8)
        self.assertLess((skills_root / "INDEX.md").stat().st_size, 4_000)
        for entry in entries:
            folder = skills_root / entry["skill"]
            self.assertTrue((folder / "QUICKSTART.md").is_file(), entry["skill"])
            self.assertLess((folder / "QUICKSTART.md").stat().st_size, 1_500)
            self.assertTrue((folder / "SKILL.md").is_file(), entry["skill"])
            self.assertLess((folder / "SKILL.md").stat().st_size, 10_000)
            self.assertTrue(entry["description"].strip(), entry["skill"])
        self.assertNotIn("ai-ml", {entry["skill"] for entry in entries})
        self.assertNotIn("electronics-iot", {entry["skill"] for entry in entries})

    def test_specialized_knowledge_is_nested_and_loaded_on_demand(self):
        project_root = Path(__file__).resolve().parents[2]
        access = SkillAccess(project_root / "prime_workspace")
        core = access.read_skill_reference("web-ui-development", "SKILL.md")
        self.assertIn("Do not automatically load animation-forge", core["content"])
        topic = access.read_skill_reference(
            "web-ui-development",
            "references/topics/brief2motion/SKILL.md",
        )
        self.assertIn("brief2motion", topic["content"])
        motion = access.read_skill_reference(
            "web-ui-development",
            "references/topics/animation-forge/SKILL.md",
        )
        self.assertIn("Animation Forge", motion["content"])
        topic_root = project_root / "prime_workspace" / "skills" / "web-ui-development" / "references" / "topics"
        self.assertLess((topic_root / "brief2motion" / "SKILL.md").stat().st_size, 5_000)
        self.assertLess((topic_root / "animation-forge" / "SKILL.md").stat().st_size, 5_000)
        self.assertTrue((topic_root / "brief2motion" / "references" / "full-guide.md").is_file())
        self.assertTrue((topic_root / "animation-forge" / "references" / "full-guide.md").is_file())

    def test_discovery_returns_at_most_three_candidates(self):
        project_root = Path(__file__).resolve().parents[2]
        access = SkillAccess(project_root / "prime_workspace")
        results = access.discover_skills("website animation design frontend")
        self.assertLessEqual(len(results["skills"]), 3)

    def test_propose_skill_improvement_matches_catalog_schema(self):
        registry = ToolRegistry()
        registry.register(
            get_tool("propose_skill_improvement"),
            self.access.propose_skill_improvement,
        )
        result = registry.execute(
            "propose_skill_improvement",
            {
                "skill": "brief2motion",
                "suggestion": "Add a short responsive-layout checklist.",
                "reason": "It would make generated pages more reliable on mobile.",
            },
        )
        self.assertEqual(result["status"], "proposal_only")
        self.assertEqual(result["suggestion"], "Add a short responsive-layout checklist.")
        self.assertEqual(result["reason"], "It would make generated pages more reliable on mobile.")
        self.assertEqual(result["proposal"], result["suggestion"])

    def test_propose_skill_improvement_requires_reason(self):
        with self.assertRaises(ValueError):
            self.access.propose_skill_improvement(
                "brief2motion",
                "Add a checklist.",
                "   ",
            )

    def test_windows_style_skill_reference_path_is_normalized(self):
        folder = self.skills / "brief2motion" / "references"
        folder.mkdir()
        (folder / "guide.md").write_text("Windows path works", encoding="utf-8")
        result = self.access.read_skill_reference(
            "brief2motion", r"references\guide.md"
        )
        self.assertEqual(result["file"], "references/guide.md")
        self.assertEqual(result["content"], "Windows path works")

    def test_old_library_is_preserved_for_recovery(self):
        project_root = Path(__file__).resolve().parents[2]
        archive = project_root / "prime_workspace" / "skills_archive_20261129"
        self.assertTrue((archive / "brief2motion" / "SKILL.md").is_file())
        self.assertTrue((archive / "animation-forge" / "SKILL.md").is_file())
        self.assertTrue((archive / "core-skills" / "ai-ml" / "SKILL.md").is_file())
        self.assertTrue((archive / "core-skills" / "electronics-iot" / "SKILL.md").is_file())
        self.assertEqual(
            sum(1 for p in archive.iterdir() if p.is_dir() and p.name != "core-skills"),
            100,
        )


if __name__ == "__main__":
    unittest.main()
