import tempfile
import unittest
from pathlib import Path

from capabilities.capability_tools import PrimeCapabilities


class SurgicalFileEditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.workspace = root / "workspace"
        self.project = root / "project"
        self.workspace.mkdir()
        self.project.mkdir()
        self.cap = PrimeCapabilities(self.workspace, self.project)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, content):
        path = self.project / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_replace_in_file_preserves_unmatched_content_and_creates_backup(self):
        path = self.write("app.js", "HEADER\nconst oldValue = 1;\nFOOTER\n")
        args = {"path": str(path), "old_text": "const oldValue = 1;", "new_text": "const newValue = 2;"}
        preview = self.cap.preview_mutation("replace_in_file", args)
        self.assertIn("-const oldValue = 1;", preview["matched_lines_preview"])
        self.assertTrue(preview["preserves_unmodified_content"])
        result = self.cap.mutate("replace_in_file", args)
        self.assertEqual(path.read_text(encoding="utf-8"), "HEADER\nconst newValue = 2;\nFOOTER\n")
        self.assertEqual(Path(result["backup"]).read_text(encoding="utf-8"), "HEADER\nconst oldValue = 1;\nFOOTER\n")

    def test_replace_requires_one_exact_match(self):
        path = self.write("repeat.txt", "same\nbody\nsame\n")
        args = {"path": str(path), "old_text": "same", "new_text": "changed"}
        with self.assertRaises(ValueError):
            self.cap.preview_mutation("replace_in_file", args)
        self.assertEqual(path.read_text(encoding="utf-8"), "same\nbody\nsame\n")

    def test_append_preserves_existing_content(self):
        path = self.write("notes.md", "# Existing\nKeep this.\n")
        args = {"path": str(path), "content": "\n## Added\nNew section.\n"}
        result = self.cap.mutate("append_file", args)
        self.assertEqual(path.read_text(encoding="utf-8"), "# Existing\nKeep this.\n\n## Added\nNew section.\n")
        self.assertIn("# Existing", Path(result["backup"]).read_text(encoding="utf-8"))

    def test_ai_server_remains_protected(self):
        path = self.write("AI_Server.py", "do not touch")
        args = {"path": str(path), "old_text": "do not touch", "new_text": "changed"}
        with self.assertRaises(PermissionError):
            self.cap.preview_mutation("replace_in_file", args)
        self.assertEqual(path.read_text(encoding="utf-8"), "do not touch")


if __name__ == "__main__":
    unittest.main()
