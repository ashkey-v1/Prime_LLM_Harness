import io
import unittest
from contextlib import redirect_stdout

from app import show_tool_result


class ToolReportingTests(unittest.TestCase):
    def render(self, name, arguments, result):
        output = io.StringIO()
        with redirect_stdout(output):
            show_tool_result(name, arguments, result)
        return output.getvalue()

    def test_memory_failure_shows_operation_and_exception(self):
        output = self.render(
            "memory",
            {"operation": "retrieve"},
            {"ok": False, "error": "sqlite3.OperationalError: database is locked"},
        )
        self.assertIn("memory / retrieve", output)
        self.assertIn("sqlite3.OperationalError: database is locked", output)

    def test_missing_error_field_shows_returned_result(self):
        output = self.render(
            "memory",
            {"operation": "store"},
            {"ok": False, "unexpected": "diagnostic payload"},
        )
        self.assertIn("Tool reported failure but supplied no error details", output)
        self.assertIn("diagnostic payload", output)

    def test_google_tool_is_not_misreported_as_memory(self):
        output = self.render(
            "gmail_search",
            {"query": "is:unread"},
            {"ok": False, "error": "HttpError 403: insufficient permissions"},
        )
        self.assertIn("[TOOL gmail_search] FAILED", output)
        self.assertIn("HttpError 403: insufficient permissions", output)
        self.assertNotIn("[TOOL memory", output)

    def test_successful_google_result_is_reported_as_completed(self):
        output = self.render(
            "gmail_status",
            {},
            {"connected": True, "email": "test@example.com"},
        )
        self.assertIn("[TOOL gmail_status] completed", output)


if __name__ == "__main__":
    unittest.main()
