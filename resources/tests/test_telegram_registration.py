import tempfile
import unittest
from pathlib import Path

from core.permission_manager import PermissionManager
from core.progressive_loader import ProgressiveLoader
from core.tool_catalog import get_tool
from core.tool_registry import ToolRegistry


class TelegramRegistrationTests(unittest.TestCase):
    def test_telegram_tools_are_progressively_loaded(self):
        registry = ToolRegistry()
        for name in ("telegram_status", "telegram_get_updates", "telegram_send_message"):
            registry.register(get_tool(name), lambda **kwargs: {"ok": True})
        loader = ProgressiveLoader(registry)
        result = loader.expand([], ["integrations"])
        self.assertEqual(
            set(result["tools_added"]),
            {"telegram_status", "telegram_get_updates", "telegram_send_message"},
        )

    def test_reads_are_automatic_but_sending_requires_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            manager = PermissionManager(Path(folder) / "audit.jsonl")
            self.assertEqual(manager.evaluate("telegram_status", {})["decision"], "allow")
            self.assertEqual(manager.evaluate("telegram_get_updates", {})["decision"], "allow")
            self.assertEqual(
                manager.evaluate("telegram_send_message", {"chat_id": "555", "text": "Hi"})["decision"],
                "approval_required",
            )


if __name__ == "__main__":
    unittest.main()
