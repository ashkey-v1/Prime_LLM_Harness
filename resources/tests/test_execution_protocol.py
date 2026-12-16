import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ExecutionProtocolTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_global_execution_contract_requires_real_verification(self):
        index = self.read("prime_workspace/skills/INDEX.md")
        prompt = self.read("prime_core.py")
        self.assertIn("observable acceptance checks", index)
        self.assertIn("real user-facing path", index)
        self.assertIn("GENERAL VERIFICATION", prompt)
        self.assertIn("compilation alone is not proof", prompt)

    def test_software_skill_checks_runtime_and_edge_cases(self):
        skill = self.read("prime_workspace/skills/software-engineering/SKILL.md")
        self.assertIn("runtime smoke test", skill)
        self.assertIn("persistence round-trips", skill)
        self.assertIn("temporary directories", skill)
        self.assertIn("Compilation proves syntax/importability only", skill)

    def test_website_design_does_not_trigger_automatic_research(self):
        skill = self.read("prime_workspace/skills/web-ui-development/SKILL.md")
        prompt = self.read("prime_core.py")
        catalogue = self.read("core/tool_catalog.py")
        self.assertIn("only when explicitly requested", skill)
        self.assertIn("Do not initiate web research", skill)
        self.assertIn("Do not start web research", prompt)
        self.assertNotIn("WEBSITE-DESIGN RESEARCH EXCEPTION", prompt)
        self.assertIn("only for research the user explicitly requested", catalogue)
        self.assertNotIn("used autonomously to inspect", catalogue)

    def test_website_output_requires_original_truthful_content_and_visual_qa(self):
        skill = self.read("prime_workspace/skills/web-ui-development/SKILL.md")
        self.assertIn("Do not invent portfolio identity details", skill)
        self.assertIn("inspect rendered desktop and mobile layouts", skill)
        self.assertIn("original design brief", skill)


if __name__ == "__main__":
    unittest.main()
