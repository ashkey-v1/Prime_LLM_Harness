import unittest

from tools import ToolExecutor
from integrations.google_tools import register_google_tools


class FakeConnector:
    def __init__(self, service):
        self.service = service
        self.calls = []

    def __getattr__(self, name):
        def call(*args, **kwargs):
            self.calls.append((name, args, kwargs))
            return {"ok": True, "service": self.service, "operation": name}
        return call


class GoogleToolRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.executor = ToolExecutor(approval_callback=lambda name, args: True)
        self.gmail = FakeConnector("gmail")
        self.calendar = FakeConnector("calendar")
        self.drive = FakeConnector("drive")
        register_google_tools(
            self.executor,
            gmail=self.gmail,
            calendar=self.calendar,
            drive=self.drive,
        )

    def test_expected_google_tools_are_exposed(self):
        names = {item["function"]["name"] for item in self.executor.definitions}
        self.assertEqual(len(names), 14)
        self.assertTrue({
            "gmail_status", "gmail_search", "gmail_read",
            "gmail_create_draft", "gmail_send_email",
            "calendar_status", "calendar_list_events", "calendar_create_event",
            "drive_status", "drive_search", "drive_read",
            "drive_create_text_file", "drive_update_text_file", "drive_trash_file",
        }.issubset(names))
        self.assertFalse(any("github" in name for name in names))

    def test_google_read_operations_do_not_prompt_for_approval(self):
        for name, args in [
            ("gmail_status", {}),
            ("gmail_search", {"query": "is:unread"}),
            ("calendar_status", {}),
            ("drive_search", {"query": "report"}),
        ]:
            result = self.executor.execute(name, args)
            self.assertTrue(result["ok"], result)
        self.assertEqual(self.executor.requires_approval("gmail_search"), False)
        self.assertEqual(self.executor.requires_approval("calendar_create_event"), True)

    def test_all_google_mutations_require_approval(self):
        names = {
            item["function"]["name"] for item in self.executor.definitions
            if item["function"]["name"] in {
                "gmail_create_draft", "gmail_send_email", "calendar_create_event",
                "drive_create_text_file", "drive_update_text_file", "drive_trash_file",
            }
        }
        self.assertEqual(len(names), 6)
        for name in names:
            self.assertTrue(self.executor.requires_approval(name), name)

    def test_gmail_search_dispatches_to_connector(self):
        result = self.executor.execute("gmail_search", {"query": "from:boss"})
        self.assertTrue(result["ok"])
        self.assertEqual(self.gmail.calls[0][0], "search")
        self.assertEqual(self.gmail.calls[0][1], ("from:boss", 10))

    def test_calendar_and_drive_dispatch_to_correct_connectors(self):
        self.executor.execute("calendar_list_events", {
            "time_min": "2026-12-18T00:00:00+05:30",
            "time_max": "2026-12-19T00:00:00+05:30",
        })
        self.executor.execute("drive_read", {"file_id": "file-123"})
        self.assertEqual(self.calendar.calls[0][0], "list_events")
        self.assertEqual(self.drive.calls[0][0], "read")


if __name__ == "__main__":
    unittest.main()
