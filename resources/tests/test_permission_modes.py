import tempfile
import unittest
from pathlib import Path

from core.permission_manager import PermissionManager


class PermissionModeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.manager = PermissionManager(Path(self.temp.name) / "audit.jsonl")

    def tearDown(self):
        self.temp.cleanup()

    def test_default_is_supervised_and_requires_approval(self):
        self.assertEqual(self.manager.mode, "supervised")
        self.assertEqual(
            self.manager.evaluate("create_file", {"path": "note.txt"})["decision"],
            "approval_required",
        )

    def test_full_mode_allows_only_workspace_mutations_without_prompt(self):
        self.manager.set_mode("full")
        self.assertEqual(
            self.manager.evaluate("create_file", {"path": "note.txt"})["decision"],
            "allow",
        )
        self.assertEqual(
            self.manager.evaluate("delete_file", {"path": "note.txt"})["decision"],
            "allow",
        )
        self.assertEqual(
            self.manager.evaluate("replace_in_file", {"path": "app.js"})["decision"],
            "allow",
        )
        self.assertEqual(
            self.manager.evaluate("append_file", {"path": "app.js"})["decision"],
            "allow",
        )
        self.assertEqual(
            self.manager.evaluate("install_package", {"package": "x"})["decision"],
            "approval_required",
        )
        self.assertEqual(
            self.manager.evaluate("terminal_run", {"command_id": "git_status"})["decision"],
            "approval_required",
        )

    def test_restricted_mode_is_read_only(self):
        self.manager.set_mode("restricted")
        self.assertEqual(
            self.manager.evaluate("read_file", {"path": "note.txt"})["decision"],
            "allow",
        )
        self.assertEqual(
            self.manager.evaluate("create_file", {"path": "note.txt"})["decision"],
            "deny",
        )
        self.assertEqual(
            self.manager.evaluate("terminate_process", {"pid": 12345})["decision"],
            "deny",
        )

    def test_full_mode_does_not_override_permanent_prohibitions(self):
        self.manager.set_mode("full")
        for name in ("change_system_settings", "delete_system_file", "delete_system_files"):
            self.assertEqual(self.manager.evaluate(name, {})["decision"], "deny")

    def test_mode_is_session_only_and_new_manager_resets_to_supervised(self):
        self.manager.set_mode("full")
        restarted = PermissionManager(Path(self.temp.name) / "other-audit.jsonl")
        self.assertEqual(restarted.mode, "supervised")

    def test_invalid_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.set_mode("unrestricted")


if __name__ == "__main__":
    unittest.main()
