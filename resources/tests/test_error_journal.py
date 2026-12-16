import tempfile
import unittest
from pathlib import Path

from core.error_journal import ErrorJournal


class ErrorJournalTests(unittest.TestCase):
    def test_records_exception_with_traceback_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = ErrorJournal(Path(tmp) / "errors.jsonl")
            try:
                raise RuntimeError("simulated database failure")
            except RuntimeError as exc:
                saved = journal.record(exc, component="memory", operation="search")
            self.assertEqual(saved["error_type"], "RuntimeError")
            self.assertIn("simulated database failure", saved["traceback"])
            self.assertEqual(saved["status"], "unresolved")
            self.assertEqual(journal.recent(1)[0]["operation"], "search")

    def test_records_returned_error_without_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = ErrorJournal(Path(tmp) / "errors.jsonl")
            journal.record("HTTP 503", component="web", operation="fetch")
            entry = journal.recent(1)[0]
            self.assertEqual(entry["error_type"], "ReportedError")
            self.assertEqual(entry["message"], "HTTP 503")

    def test_corrupt_lines_do_not_hide_valid_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "errors.jsonl"
            path.write_text("{bad json}\n" + '{"component":"test"}\n', encoding="utf-8")
            self.assertEqual(ErrorJournal(path).recent(5), [{"component": "test"}])


if __name__ == "__main__":
    unittest.main()
