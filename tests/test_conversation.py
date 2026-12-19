import tempfile
import unittest
from pathlib import Path

from memory import MemoryLifecycle, MemoryStore
from prime import ConversationSession
from skill_runtime import SkillRuntime
from tools import ToolExecutor


class ConversationSessionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = MemoryStore(Path(self.temp_dir.name) / "memory.db")
        self.lifecycle = MemoryLifecycle(
            self.store, lambda prompt: {"summary": "Test active summary."}
        )
        self.stream_requests = []
        self.session = ConversationSession(
            memory=self.lifecycle,
            system_prompt="You are PRIME.",
            stream_call=self.fake_stream,
        )

    def tearDown(self):
        self.store.close()
        self.temp_dir.cleanup()

    def fake_stream(self, messages, on_delta, **kwargs):
        self.stream_requests.append(messages)
        on_delta("Streamed ")
        on_delta("answer.")
        messages.append({"role": "assistant", "content": "Streamed answer."})
        return "Streamed answer."

    def test_stream_passes_system_prompt_and_conversation_history(self):
        self.session.send_stream("Hi", lambda _: None)
        self.session.send_stream("What did I just say?", lambda _: None)
        request = self.stream_requests[-1]
        self.assertEqual(request[0]["role"], "system")
        self.assertIn("You are PRIME.", request[0]["content"])
        self.assertEqual(request[1]["content"], "Hi")
        self.assertEqual(request[2]["content"], "Streamed answer.")
        self.assertEqual(request[3]["content"], "What did I just say?")

    def test_external_tools_share_the_same_executor_and_are_passed_to_model(self):
        executor = ToolExecutor()
        definition = {
            "type": "function",
            "function": {
                "name": "mcp__demo__lookup",
                "description": "Look up a demo record.",
                "parameters": {"type": "object", "properties": {}},
            },
        }
        executor.register(definition, lambda args: {"ok": True})
        session = ConversationSession(
            memory=self.lifecycle,
            system_prompt="You are PRIME.",
            stream_call=self.fake_stream,
            tool_executor=executor,
        )
        session.send_stream("Use a capability.", lambda _: None)
        # The adapter receives the unified tool list and matching handlers.
        # Capture kwargs through a dedicated stream callback.
        captured = {}
        def capture(messages, on_delta, **kwargs):
            captured.update(kwargs)
            on_delta("Done.")
            messages.append({"role": "assistant", "content": "Done."})
            return "Done."
        session.stream_call = capture
        session.send_stream("Use it again.", lambda _: None)
        self.assertIn(definition, captured["tools"])
        self.assertIn("mcp__demo__lookup", captured["tool_handlers"])
        self.assertIn("memory", captured["tool_handlers"])

    def test_active_memory_is_added_to_system_context(self):
        self.store.update_memory(
            memory_id="active:personal",
            content={"summary": "User prefers Python."},
            expected_revision=0,
            change_summary="Test active context.",
        )
        self.session.active_context = self.lifecycle.load_active_context()
        self.assertIn("User prefers Python.", self.session._system_message()["content"])

    def test_model_memory_tool_stores_and_verifies_record(self):
        result = self.session.execute_memory_tool({
            "operation": "store",
            "domain": "personal",
            "memory_type": "preference",
            "subject": "favorite color",
            "content": {"value": "red", "summary": "User's favorite color is red."},
        })
        self.assertTrue(result["ok"])
        self.assertEqual(result["record"]["content"]["value"], "red")
        saved = self.store.retrieve_memory(stage="extended")
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["id"], result["record"]["id"])
        self.assertEqual(self.store.retrieve_memory(stage="active")[0]["content"]["summary"],
                         "Test active summary.")

    def test_duplicate_work_store_returns_existing_record_for_model_merge(self):
        existing = self.store.store_memory(
            domain="work",
            memory_type="project",
            subject="PRIME V2",
            content={"summary": "Initial harness."},
        )
        result = self.session.execute_memory_tool({
            "operation": "store",
            "domain": "work",
            "memory_type": "project",
            "subject": "prime v2",
            "content": {"summary": "Native memory tool added."},
        })
        self.assertFalse(result["ok"])
        self.assertEqual(result["existing"]["id"], existing["id"])
        self.assertEqual(result["existing"]["revision"], 1)

    def test_store_is_reported_successful_if_summary_refresh_fails_after_commit(self):
        self.lifecycle.model_call = lambda prompt: "not valid summary JSON"
        result = self.session.execute_memory_tool({
            "operation": "store",
            "domain": "personal",
            "memory_type": "preference",
            "subject": "favorite color",
            "content": {"value": "red"},
        })
        self.assertTrue(result["ok"])
        self.assertIn("summary refresh failed", result["warning"])
        persisted = self.store.retrieve_memory(stage="extended")
        self.assertEqual(persisted[0]["content"]["value"], "red")

    def test_model_memory_tool_updates_only_matching_revision(self):
        record = self.store.store_memory(
            domain="work",
            memory_type="project",
            subject="PRIME V2",
            content={"summary": "Initial architecture."},
        )
        result = self.session.execute_memory_tool({
            "operation": "update",
            "memory_id": record["id"],
            "expected_revision": 1,
            "content": {"summary": "Native model-selected memory tools."},
            "change_summary": "Updated architecture decision.",
        })
        self.assertTrue(result["ok"])
        self.assertEqual(result["record"]["revision"], 2)
        with self.assertRaisesRegex(ValueError, "Revision conflict"):
            self.session.execute_memory_tool({
                "operation": "update",
                "memory_id": record["id"],
                "expected_revision": 1,
                "content": {"summary": "Stale content."},
                "change_summary": "Stale write.",
            })

    def test_lifecycle_update_refreshes_active_summary_and_last_delete_clears_it(self):
        record = self.lifecycle.store_memory(
            domain="personal",
            memory_type="preference",
            subject="preferred language",
            content={"summary": "Prefers Python."},
        )
        self.assertEqual(len(self.store.retrieve_memory(stage="active")), 1)

        updated = self.lifecycle.update_memory(
            memory_id=record["id"],
            content={"summary": "Prefers Rust."},
            expected_revision=1,
            change_summary="User changed preference.",
        )
        self.assertEqual(updated["revision"], 2)
        self.assertEqual(len(self.store.retrieve_memory(stage="active")), 1)

        self.assertTrue(self.lifecycle.remove_memory(memory_id=record["id"]))
        self.assertEqual(self.store.retrieve_memory(stage="extended"), [])
        self.assertEqual(self.store.retrieve_memory(stage="active"), [])

    def test_model_memory_tool_retrieves_extended_memory(self):
        record = self.store.store_memory(
            domain="work",
            memory_type="project",
            subject="ORBIT",
            content={"summary": "Room temperature and humidity monitor."},
        )
        result = self.session.execute_memory_tool({
            "operation": "retrieve",
            "stage": "extended",
            "query": "humidity",
            "limit": 5,
        })
        self.assertTrue(result["ok"])
        self.assertEqual([item["id"] for item in result["records"]], [record["id"]])

    def test_memory_retrieval_can_filter_by_subject_and_type(self):
        wanted = self.store.store_memory(
            domain="work",
            memory_type="project",
            subject="PRIME V2",
            content={"summary": "Model-selected memory tools."},
        )
        self.store.store_memory(
            domain="work",
            memory_type="project",
            subject="ORBIT",
            content={"summary": "Environmental monitor."},
        )
        result = self.session.execute_memory_tool({
            "operation": "retrieve",
            "stage": "extended",
            "domain": "work",
            "memory_type": "project",
            "subject": "PRIME V2",
        })
        self.assertEqual([item["id"] for item in result["records"]], [wanted["id"]])

    def test_memory_tool_rejects_unapproved_operations_and_bad_arguments(self):
        with self.assertRaisesRegex(ValueError, "operation must be"):
            self.session.execute_memory_tool({"operation": "delete", "memory_id": "mem_x"})
        with self.assertRaisesRegex(ValueError, "Store requires"):
            self.session.execute_memory_tool({"operation": "store"})

    def test_streaming_forwards_chunks_and_keeps_complete_message(self):
        emitted = []
        answer = self.session.send_stream("Stream this.", emitted.append)
        self.assertEqual(emitted, ["Streamed ", "answer."])
        self.assertEqual(answer, "Streamed answer.")
        self.assertEqual(self.session.messages[-1],
                         {"role": "assistant", "content": "Streamed answer."})

    def test_memory_phrasing_is_not_intercepted_by_the_harness(self):
        self.session.send_stream(
            "Remember that my favorite fruit is apples.", lambda _: None
        )
        self.assertEqual(self.store.retrieve_memory(stage="extended"), [])
        self.assertEqual(self.stream_requests[-1][-2]["content"],
                         "Remember that my favorite fruit is apples.")

    def test_failed_chat_call_does_not_leave_unanswered_user_message(self):
        def broken_stream(messages, on_delta, **kwargs):
            raise RuntimeError("Model unavailable.")
        self.session.stream_call = broken_stream
        with self.assertRaises(RuntimeError):
            self.session.send_stream("Are you there?", lambda _: None)
        self.assertEqual(self.session.messages, [])

    def test_keyboard_interrupt_does_not_leave_unanswered_user_message(self):
        def interrupted_stream(messages, on_delta, **kwargs):
            raise KeyboardInterrupt()
        self.session.stream_call = interrupted_stream
        with self.assertRaises(KeyboardInterrupt):
            self.session.send_stream("Stop this generation.", lambda _: None)
        self.assertEqual(self.session.messages, [])

    def test_clear_history_does_not_delete_persistent_memory(self):
        self.store.store_memory(
            domain="personal",
            memory_type="preference",
            subject="language",
            content={"summary": "Prefers Python."},
        )
        self.session.send_stream("Hi", lambda _: None)
        self.session.clear_conversation()
        self.assertEqual(self.session.messages, [])
        self.assertEqual(len(self.store.retrieve_memory(stage="extended")), 1)


    def test_skill_catalogue_is_always_available_without_loading_manuals(self):
        skills_root = Path(__file__).resolve().parents[1] / "skills"
        runtime = SkillRuntime(skills_root)
        session = ConversationSession(
            memory=self.lifecycle, system_prompt="You are PRIME.",
            stream_call=self.fake_stream, skills=runtime,
        )
        system = session._system_message()["content"]
        self.assertIn("AVAILABLE SKILLS", system)
        self.assertIn("web-ui-development:", system)
        self.assertNotIn("# Web UI Development", system)

    def test_skill_tool_loads_manual_and_reads_only_requested_resource(self):
        skills_root = Path(__file__).resolve().parents[1] / "skills"
        runtime = SkillRuntime(skills_root)
        result = runtime.execute({"operation": "load", "skill_id": "software-engineering"})
        self.assertTrue(result["ok"])
        self.assertIn("How to use this skill productively", result["content"])
        self.assertIn("Resource map", result["content"])
        listing = runtime.execute({
            "operation": "read", "skill_id": "software-engineering", "path": "references"
        })
        self.assertTrue(listing["ok"])
        self.assertTrue(listing["entries"])


if __name__ == "__main__":
    unittest.main()
