import unittest

import prime_core


class VoiceProgressDescriptionTests(unittest.TestCase):
    def test_request_filler_is_task_specific_without_claiming_edit_started(self):
        message = prime_core._request_activity_message([
            {"role": "user", "content": "Please update the CSS styling on the landing page."}
        ])
        self.assertIn("CSS", message)
        self.assertIn("working out", message)

    def test_explicit_filename_is_used_in_request_filler(self):
        message = prime_core._request_activity_message([
            {"role": "user", "content": "Please review styles.css and improve it."}
        ])
        self.assertIn("styles.css", message)

    def test_started_file_edit_names_the_actual_file(self):
        message = prime_core._tool_activity_message(
            "edit_file", {"path": "assets/css/styles.css", "content": "..."}
        )
        self.assertEqual(message, "I'm updating styles.css.")

    def test_started_test_run_names_the_target(self):
        message = prime_core._tool_activity_message(
            "run_tests", {"path": "tests", "test_target": "test_voice_progress.py"}
        )
        self.assertIn("test_voice_progress.py", message)

    def test_memory_and_web_actions_have_distinct_updates(self):
        self.assertIn("saved project context", prime_core._tool_activity_message("search_memory", {}))
        self.assertIn("searching for", prime_core._tool_activity_message("web_search", {"query": "Piper TTS"}))


if __name__ == "__main__":
    unittest.main()
