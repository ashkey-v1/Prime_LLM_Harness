import unittest
from datetime import timezone

from prime_workspace.integrations.calendar import GoogleCalendarConnector
from prime_workspace.integrations.mcp_server import mcp
import prime_core


class TestGoogleCalendarConnector(unittest.TestCase):
    def test_timezone_aware_datetime_parses(self):
        parsed = GoogleCalendarConnector._parse_datetime(
            "2026-12-14T10:30:00+05:30", "start"
        )
        self.assertEqual(parsed.utcoffset().total_seconds(), 19800)

    def test_z_suffix_parses_as_utc(self):
        parsed = GoogleCalendarConnector._parse_datetime(
            "2026-12-14T05:00:00Z", "start"
        )
        self.assertEqual(parsed.tzinfo, timezone.utc)

    def test_rejects_timezone_naive_datetime(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            GoogleCalendarConnector._parse_datetime(
                "2026-12-14T10:30:00", "start"
            )

    def test_rejects_invalid_datetime(self):
        with self.assertRaisesRegex(ValueError, "valid ISO-8601"):
            GoogleCalendarConnector._parse_datetime("not-a-date", "start")

    def test_calendar_tools_are_progressively_loaded(self):
        initial = prime_core.progressive_loader.initial_tools()
        initial_names = {item["function"]["name"] for item in initial}
        self.assertIn("request_capabilities", initial_names)
        self.assertIn("search_memory", initial_names)
        self.assertIn("load_skill", initial_names)
        result = prime_core.progressive_loader.expand(
            {"request_capabilities"}, ["integrations"]
        )
        names = set(result["tools_added"])
        self.assertIn("calendar_status", names)
        self.assertIn("calendar_list_events", names)
        self.assertIn("calendar_create_event", names)
        self.assertIn("gmail_search", names)

    def test_calendar_reads_are_automatic_and_create_requires_approval(self):
        manager = prime_core.permission_manager
        previous_mode = manager.mode
        try:
            manager.set_mode("supervised")
            self.assertEqual(
                manager.evaluate("calendar_status", {})["decision"], "allow"
            )
            self.assertEqual(
                manager.evaluate(
                    "calendar_list_events",
                    {
                        "time_min": "2026-12-14T00:00:00+05:30",
                        "time_max": "2026-12-15T00:00:00+05:30",
                    },
                )["decision"],
                "allow",
            )
            self.assertEqual(
                manager.evaluate(
                    "calendar_create_event",
                    {
                        "summary": "Test",
                        "start": "2026-12-14T10:00:00+05:30",
                        "end": "2026-12-14T11:00:00+05:30",
                    },
                )["decision"],
                "approval_required",
            )
        finally:
            manager.set_mode(previous_mode)

    def test_shared_mcp_gateway_imports(self):
        self.assertEqual(mcp.name, "PRIME Integrations")


if __name__ == "__main__":
    unittest.main()
