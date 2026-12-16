from pathlib import Path

root = Path(r"D:\Recieve\project_ava")
module = root / "capabilities" / "filesystem_tools.py"
source = module.read_text(encoding="utf-8")
old = '''    def propose_skill_improvement(self, skill, proposal):
        self._skill_dir(skill)
        if not isinstance(proposal, str) or not proposal.strip():
            raise ValueError("A non-empty improvement proposal is required.")
        return {
            "status": "proposal_only",
            "skill": skill,
            "proposal": proposal.strip(),
            "note": "No skill files were changed. The user must manually review and apply this proposal."
        }
'''
new = '''    def propose_skill_improvement(self, skill, suggestion, reason):
        """Return a review-only improvement proposal; never modify installed skills."""
        self._skill_dir(skill)
        if not isinstance(suggestion, str) or not suggestion.strip():
            raise ValueError("A non-empty improvement suggestion is required.")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("A non-empty reason is required.")
        suggestion = suggestion.strip()
        reason = reason.strip()
        return {
            "status": "proposal_only",
            "skill": skill,
            "suggestion": suggestion,
            "reason": reason,
            # Keep the previous result key for any existing consumers.
            "proposal": suggestion,
            "note": "No skill files were changed. The user must manually review and apply this proposal."
        }
'''
if old not in source:
    raise SystemExit("Expected old SkillAccess method was not found; no patch applied.")
module.write_text(source.replace(old, new), encoding="utf-8")

test = root / "resources" / "tests" / "test_skill_index.py"
source = test.read_text(encoding="utf-8")
source = source.replace(
    "from capabilities.capability_tools import PrimeCapabilities\n",
    "from capabilities.capability_tools import PrimeCapabilities\n"
    "from core.tool_catalog import get_tool\n"
    "from core.tool_registry import ToolRegistry\n"
)
marker = "    def test_old_library_is_preserved_for_recovery(self):\n"
test_method = '''    def test_propose_skill_improvement_matches_catalog_schema(self):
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

'''
if marker not in source:
    raise SystemExit("Test insertion point not found; method patch applied but test patch not applied.")
if "test_propose_skill_improvement_matches_catalog_schema" not in source:
    source = source.replace(marker, test_method + marker)
test.write_text(source, encoding="utf-8")
print("PATCH_APPLIED")
