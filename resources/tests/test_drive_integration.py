import unittest
import tempfile
from pathlib import Path

from prime_workspace.integrations.drive import GoogleDriveConnector, MAX_TEXT_BYTES, SUPPORTED_TEXT_TYPES
from core.progressive_loader import ProgressiveLoader
from core.tool_catalog import get_tool
from core.permission_manager import PermissionManager


class Registry:
    def names(self):
        return {"drive_status", "drive_search", "drive_read", "drive_create_file", "drive_update_file", "drive_trash_file", "gmail_search"}

    def available(self, names):
        return [{"type": "function", "function": {"name": name}} for name in sorted(names)]


class DriveIntegrationTests(unittest.TestCase):
    def test_limits_and_supported_types(self):
        self.assertEqual(MAX_TEXT_BYTES, 2_000_000)
        self.assertIn("text/plain", SUPPORTED_TEXT_TYPES)

    def test_empty_search_rejected_without_network(self):
        with self.assertRaises(ValueError):
            GoogleDriveConnector().search(" ")

    def test_empty_file_id_rejected_without_network(self):
        with self.assertRaises(ValueError):
            GoogleDriveConnector().read(" ")

    def test_drive_tools_load_with_integrations(self):
        result = ProgressiveLoader(Registry()).expand([], ["integrations"])
        names = set(result["tools_added"])
        self.assertTrue({"drive_status", "drive_search", "drive_read"}.issubset(names))
        self.assertIn("gmail_search", names)

    def test_drive_mutations_require_approval(self):
        self.assertEqual(get_tool("drive_create_file")["approval"], "per_action")
        self.assertEqual(get_tool("drive_update_file")["approval"], "per_action")
        self.assertEqual(get_tool("drive_trash_file")["risk"], "critical")

    def test_drive_reads_are_automatic_but_mutations_are_not(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = PermissionManager(str(Path(temp_dir) / "audit.jsonl"))
            for name in ("drive_status", "drive_search", "drive_read"):
                self.assertEqual(manager.evaluate(name, {})["decision"], "allow")
            for name in ("drive_create_file", "drive_update_file", "drive_trash_file"):
                self.assertEqual(manager.evaluate(name, {})["decision"], "approval_required")


if __name__ == "__main__":
    unittest.main()
