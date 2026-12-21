import json
import tempfile
import unittest
from pathlib import Path

from automatic_memory import AutomaticMemory
from memory import MemoryLifecycle, MemoryStore
from prime import ConversationSession


class AutomaticMemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = MemoryStore(Path(self.temp_dir.name) / "memory.db")
        self.calls = []

        def model_call(prompt):
            self.calls.append(prompt)
            if "quiet memory organizer" in prompt:
                return json.dumps({"memories": [{
                    "domain": "work",
                    "type": "project",
                    "subject": "PRIME V2",
                    "content": {
                        "summary": "User is building PRIME V2 with automatic deferred chat memory."
                    },
                    "importance": 5,
                }]})
            return json.dumps({"summary": "Current work includes PRIME V2 and automatic memory."})

        self.model_call = model_call
        self.lifecycle = MemoryLifecycle(self.store, model_call)
        self.automatic = AutomaticMemory(self.store, self.lifecycle, model_call)

    def tearDown(self):
        self.automatic.close()
        self.store.close()
        self.temp_dir.cleanup()

    def test_recording_does_not_call_the_model(self):
        self.automatic.record_turn("I prefer concise answers.", "I will keep answers concise.")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.automatic.pending_count(), 1)

    def test_conversation_session_journals_only_after_successful_response(self):
        def stream_call(messages, on_delta, **kwargs):
            on_delta("Got it.")
            return "Got it."

        session = ConversationSession(
            memory=self.lifecycle,
            system_prompt="You are PRIME.",
            stream_call=stream_call,
        )
        try:
            answer = session.send_stream("I prefer concise answers.", lambda _delta: None)
            self.assertEqual(answer, "Got it.")
            self.assertEqual(session.automatic_memory.pending_count(), 1)
            self.assertEqual(self.calls, [])
        finally:
            session.automatic_memory.close()

    def test_consolidation_saves_memory_and_clears_journal(self):
        self.automatic.record_turn(
            "I am building PRIME V2 and want automatic memory without interrupting chat.",
            "We can record turns and consolidate them later.",
        )
        result = self.automatic.consolidate_pending()
        self.assertEqual(result, {"turns": 1, "saved": 1, "updated": 0})
        self.assertEqual(self.automatic.pending_count(), 0)
        records = self.store.retrieve_memory(
            stage="extended", domain="work", memory_type="project", subject="PRIME V2"
        )
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["source"], "automatic_conversation")
        self.assertEqual(len(self.calls), 2)  # extraction plus one active-summary refresh

    def test_low_importance_memory_is_ignored(self):
        self.automatic.record_turn("What is the weather?", "It is sunny.")
        self.automatic.model_call = lambda prompt: json.dumps({"memories": [{
            "domain": "personal",
            "type": "fact",
            "subject": "temporary weather",
            "content": {"summary": "The user asked about the weather today."},
            "importance": 1,
        }]})
        result = self.automatic.consolidate_pending()
        self.assertEqual(result["saved"], 0)
        self.assertEqual(self.automatic.pending_count(), 0)
        self.assertEqual(self.store.retrieve_memory(stage="extended"), [])

    def test_sensitive_memory_type_is_rejected(self):
        candidate = {
            "domain": "personal",
            "type": "health",
            "subject": "medical condition",
            "content": {"summary": "Sensitive personal medical information."},
            "importance": 5,
        }
        self.assertIsNone(AutomaticMemory._safe_candidate(candidate))


if __name__ == "__main__":
    unittest.main()
