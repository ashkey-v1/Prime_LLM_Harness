import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2] / 'prime_workspace' / 'skills' / 'web-ui-development' / 'references' / 'topics' / 'brief2motion'
DIRECTIONS = SKILL_ROOT / 'references' / 'design-directions.md'

class DesignDirectionTests(unittest.TestCase):
    def test_direction_library_has_distinct_choices(self):
        content = DIRECTIONS.read_text(encoding='utf-8')
        headings = [line[4:] for line in content.splitlines() if line.startswith('### ') and line[4:5].isdigit()]
        self.assertEqual(len(headings), 8)
        self.assertEqual(len(set(headings)), 8)
        self.assertIn('three or four genuinely different directions', content)
        self.assertIn('Do not start creating or modifying project files', content)

    def test_all_referenced_style_and_pattern_files_exist(self):
        content = DIRECTIONS.read_text(encoding='utf-8')
        refs = []
        for line in content.splitlines():
            for part in line.split(chr(96)):
                if part.startswith(('styles/', 'patterns/')) and part.endswith('.md'):
                    refs.append(part)
        self.assertGreater(len(refs), 0)
        missing = [ref for ref in refs if not (SKILL_ROOT / 'references' / ref).is_file()]
        self.assertEqual(missing, [])

    def test_skill_requires_design_choice_for_new_builds(self):
        content = (SKILL_ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('Offer design directions before building', content)
        self.assertIn('Wait for that choice', content)
        self.assertIn('small isolated change', content)

if __name__ == '__main__':
    unittest.main()
