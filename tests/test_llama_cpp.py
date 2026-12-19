import json
import unittest
from unittest.mock import patch

from prime import LlamaCppAdapter, LlamaCppError, MEMORY_TOOL


class FakeResponse:
    def __init__(self, payload=None, events=None):
        self.payload = json.dumps(payload or {}).encode("utf-8")
        self.events = events or []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload

    def __iter__(self):
        return iter(self.events)


def sse(payload):
    return ("data: " + json.dumps(payload) + "\n").encode("utf-8")


class LlamaCppAdapterTests(unittest.TestCase):
    def test_stream_forwards_text_chunks_immediately(self):
        events = [
            sse({"choices": [{"delta": {"content": "First "}}]}),
            sse({"choices": [{"delta": {"content": "word"}}]}),
            b"data: [DONE]\n",
        ]
        chunks = []
        with patch("prime.urlopen", return_value=FakeResponse(events=events)) as mocked:
            answer = LlamaCppAdapter().chat_stream(
                [{"role": "user", "content": "Hi"}], chunks.append,
                tools=[MEMORY_TOOL], tool_handler=lambda args: {"ok": True},
            )
        self.assertEqual("".join(chunks), "First word")
        self.assertEqual(answer, "First word")
        payload = json.loads(mocked.call_args.args[0].data.decode("utf-8"))
        self.assertTrue(payload["stream"])
        self.assertEqual(payload["tools"], [MEMORY_TOOL])
        self.assertEqual(payload["tool_choice"], "auto")

    def test_empty_stream_error_reports_finish_reason_and_observed_channels(self):
        events = [
            sse({"choices": [{"delta": {"reasoning_content": "Thinking..."}, "finish_reason": "stop"}]}),
            b"data: [DONE]\\n",
        ]
        with patch("prime.urlopen", return_value=FakeResponse(events=events)):
            with self.assertRaisesRegex(
                LlamaCppError,
                r"finish_reason=stop, events=1, reasoning=True, content_delta=False",
            ):
                LlamaCppAdapter().chat_stream(
                    [{"role": "user", "content": "Hello"}],
                    lambda _: None,
                    on_reasoning=lambda _: None,
                )

    def test_native_memory_tool_call_executes_then_streams_final_answer(self):
        tool_events = [
            sse({"choices": [{"delta": {"tool_calls": [{
                "index": 0, "id": "call_1", "type": "function",
                "function": {"name": "memory", "arguments": "{\"operation\":\"retrieve\","},
            }]}}]}),
            sse({"choices": [{"delta": {"tool_calls": [{
                "index": 0,
                "function": {"arguments": "\"stage\":\"extended\"}"},
            }]}, "finish_reason": "tool_calls"}]}),
            b"data: [DONE]\n",
        ]
        final_events = [
            sse({"choices": [{"delta": {"content": "I checked "}}]}),
            sse({"choices": [{"delta": {"content": "your memory."}}]}),
            b"data: [DONE]\n",
        ]
        responses = [
            FakeResponse(events=tool_events),
            FakeResponse(events=final_events),
        ]
        tool_results = []
        visible = []
        messages = [{"role": "user", "content": "Check my memory."}]

        def execute(arguments):
            self.assertEqual(arguments, {"operation": "retrieve", "stage": "extended"})
            return {"ok": True, "operation": "retrieve", "records": []}

        def on_tool(name, arguments, result):
            tool_results.append((name, arguments, result))

        with patch("prime.urlopen", side_effect=responses) as mocked:
            answer = LlamaCppAdapter().chat_stream(
                messages, visible.append, tools=[MEMORY_TOOL],
                tool_handler=execute, on_tool=on_tool,
            )

        self.assertEqual(answer, "I checked your memory.")
        self.assertEqual("".join(visible), "I checked your memory.")
        self.assertEqual(len(tool_results), 1)
        self.assertEqual(tool_results[0][0], "memory")
        self.assertEqual(messages[1]["role"], "assistant")
        self.assertEqual(messages[1]["tool_calls"][0]["id"], "call_1")
        self.assertEqual(messages[2]["role"], "tool")
        self.assertEqual(json.loads(messages[2]["content"])["ok"], True)
        self.assertEqual(messages[3], {"role": "assistant", "content": answer})
        self.assertEqual(mocked.call_count, 2)

    def test_more_than_three_tool_rounds_are_allowed_until_final_text(self):
        def tool_event(call_id):
            return [
                sse({"choices": [{"delta": {"tool_calls": [{
                    "index": 0,
                    "id": call_id,
                    "function": {
                        "name": "memory",
                        "arguments": json.dumps({"operation": "retrieve"}),
                    },
                }]}}]}),
                b"data: [DONE]\\n",
            ]

        responses = [
            FakeResponse(events=tool_event(f"call_{index}"))
            for index in range(1, 6)
        ]
        responses.append(FakeResponse(events=[
            sse({"choices": [{"delta": {"content": "Final answer."}}]}),
            b"data: [DONE]\\n",
        ]))
        executed = []
        with patch("prime.urlopen", side_effect=responses) as mocked:
            answer = LlamaCppAdapter().chat_stream(
                [{"role": "user", "content": "Use memory repeatedly."}],
                lambda _: None,
                tools=[MEMORY_TOOL],
                tool_handler=lambda args: executed.append(args) or {"ok": True, "records": []},
            )
        self.assertEqual(answer, "Final answer.")
        self.assertEqual(len(executed), 5)
        self.assertEqual(mocked.call_count, 6)
        payloads = [
            json.loads(call.args[0].data.decode("utf-8"))
            for call in mocked.call_args_list
        ]
        self.assertTrue(all(item["tool_choice"] == "auto" for item in payloads))

    def test_tool_execution_failure_is_returned_to_model_not_reported_as_success(self):
        events = [
            sse({"choices": [{"delta": {"tool_calls": [{
                "index": 0, "id": "call_bad",
                "function": {"name": "memory", "arguments": "{\"operation\":\"delete\"}"},
            }]}}]}),
            b"data: [DONE]\n",
        ]
        final = [sse({"choices": [{"delta": {"content": "I could not do that."}}]}),
                 b"data: [DONE]\n"]
        messages = [{"role": "user", "content": "Delete this memory."}]
        with patch("prime.urlopen", side_effect=[
            FakeResponse(events=events), FakeResponse(events=final)
        ]):
            answer = LlamaCppAdapter().chat_stream(
                messages, lambda _: None, tools=[MEMORY_TOOL],
                tool_handler=lambda args: (_ for _ in ()).throw(ValueError("Not allowed.")),
            )
        tool_result = json.loads(messages[2]["content"])
        self.assertFalse(tool_result["ok"])
        self.assertIn("Not allowed", tool_result["error"])
        self.assertEqual(answer, "I could not do that.")

    def test_generate_file_content_uses_separate_no_tools_stream_and_preserves_whitespace(self):
        events = [
            sse({"choices": [{"delta": {"content": "  <html>\n"}}]}),
            sse({"choices": [{"delta": {"content": "large file\n"}, "finish_reason": "stop"}]}),
            b"data: [DONE]\n",
        ]
        progress = []
        with patch("prime.urlopen", return_value=FakeResponse(events=events)) as mocked:
            content = LlamaCppAdapter().generate_file_content(
                "Build a complete page.",
                on_progress=progress.append,
                context="USER: Use a dark blue theme.\\nASSISTANT: Understood.",
            )
        self.assertEqual(content, "  <html>\nlarge file\n")
        payload = json.loads(mocked.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(payload["max_tokens"], -1)
        self.assertNotIn("tools", payload)
        self.assertIn("Build a complete page.", payload["messages"][1]["content"])
        self.assertIn("Use a dark blue theme.", payload["messages"][1]["content"])
        self.assertEqual(progress, [])

    def test_generate_file_content_rejects_token_limit_and_missing_done_marker(self):
        truncated = [
            sse({"choices": [{"delta": {"content": "partial"}, "finish_reason": "length"}]}),
            b"data: [DONE]\n",
        ]
        with patch("prime.urlopen", return_value=FakeResponse(events=truncated)):
            with self.assertRaisesRegex(LlamaCppError, "context limit"):
                LlamaCppAdapter().generate_file_content("Generate a long file.")

        incomplete = [sse({"choices": [{"delta": {"content": "partial"}}]})]
        with patch("prime.urlopen", return_value=FakeResponse(events=incomplete)):
            with self.assertRaisesRegex(LlamaCppError, "completion marker"):
                LlamaCppAdapter().generate_file_content("Generate a file.")

    def test_generate_file_tool_receives_recent_conversation_context(self):
        tool = {
            "type": "function",
            "function": {
                "name": "workspace_generate_file",
                "parameters": {"type": "object", "properties": {}},
            },
        }
        tool_events = [
            sse({"choices": [{"delta": {"tool_calls": [{
                "index": 0,
                "id": "call_generate",
                "type": "function",
                "function": {
                    "name": "workspace_generate_file",
                    "arguments": json.dumps({
                        "path": "index.html",
                        "instructions": "Build the landing page.",
                    }),
                },
            }]}}]}),
            b"data: [DONE]\n",
        ]
        final_events = [
            sse({"choices": [{"delta": {"content": "The file is ready."}}]}),
            b"data: [DONE]\n",
        ]
        received = []
        messages = [{"role": "user", "content": "Create a dark blue conference website."}]
        with patch("prime.urlopen", side_effect=[
            FakeResponse(events=tool_events),
            FakeResponse(events=final_events),
        ]):
            answer = LlamaCppAdapter().chat_stream(
                messages,
                lambda _: None,
                tools=[tool],
                tool_handlers={
                    "workspace_generate_file": lambda args: received.append(args) or {"ok": True}
                },
            )
        self.assertEqual(answer, "The file is ready.")
        self.assertIn("dark blue conference website", received[0]["_prime_conversation_context"])
        self.assertEqual(received[0]["instructions"], "Build the landing page.")

    def test_complete_uses_low_temperature_and_prompt_as_user_message(self):
        response = {"choices": [{"message": {
            "role": "assistant", "content": '{"summary":"compact"}'
        }, "finish_reason": "stop"}]}
        with patch("prime.urlopen", return_value=FakeResponse(response)) as mocked:
            result = LlamaCppAdapter().complete("Return summary JSON.")
        self.assertEqual(result, '{"summary":"compact"}')
        payload = json.loads(mocked.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(payload["temperature"], 0.0)
        self.assertEqual(payload["messages"], [
            {"role": "user", "content": "Return summary JSON."}
        ])

    def test_model_list_reads_openai_compatible_data(self):
        with patch("prime.urlopen", return_value=FakeResponse({
            "data": [{"id": "local-model"}]
        })):
            self.assertEqual(LlamaCppAdapter().list_models(), [{"id": "local-model"}])


    def test_skill_tool_dispatch_uses_named_handler(self):
        tool_events = [
            sse({"choices": [{"delta": {"tool_calls": [{
                "index": 0, "id": "call_skill", "type": "function",
                "function": {"name": "skill", "arguments": json.dumps({"operation": "load", "skill_id": "web-ui-development"})},
            }]}}]}),
            b"data: [DONE]\\n",
        ]
        final_events = [
            sse({"choices": [{"delta": {"content": "I loaded the web UI skill."}}]}),
            b"data: [DONE]\\n",
        ]
        calls = []
        messages = [{"role": "user", "content": "Use the frontend skill."}]

        def load_skill(arguments):
            calls.append(arguments)
            return {"ok": True, "operation": "load", "skill_id": arguments["skill_id"], "path": "web-ui-development/SKILL.md"}

        with patch("prime.urlopen", side_effect=[
            FakeResponse(events=tool_events), FakeResponse(events=final_events)
        ]):
            answer = LlamaCppAdapter().chat_stream(
                messages, lambda _: None, tools=[{"type": "function", "function": {"name": "skill"}}],
                tool_handlers={"skill": load_skill},
            )

        self.assertEqual(answer, "I loaded the web UI skill.")
        self.assertEqual(calls, [{"operation": "load", "skill_id": "web-ui-development"}])
        self.assertEqual(messages[2]["role"], "tool")
        self.assertIn("web-ui-development/SKILL.md", messages[2]["content"])


    def test_xml_style_tool_call_is_normalized_and_executed(self):
        xml = (
            "<tool_call><function=skill>"
            "<parameter=operation>load</parameter>"
            "<parameter=skill_id>project-planning</parameter>"
            "</function></tool_call>"
        )
        tool_events = [
            sse({"choices": [{"delta": {"content": xml[:31]}}]}),
            sse({"choices": [{"delta": {"content": xml[31:]}}]}),
            b"data: [DONE]\\n",
        ]
        final_events = [
            sse({"choices": [{"delta": {"content": "Skill loaded."}}]}),
            b"data: [DONE]\\n",
        ]
        visible = []
        executed = []
        messages = [{"role": "user", "content": "Load the planning skill."}]

        def load_skill(arguments):
            executed.append(arguments)
            return {"ok": True, "loaded": arguments["skill_id"]}

        with patch("prime.urlopen", side_effect=[
            FakeResponse(events=tool_events), FakeResponse(events=final_events)
        ]):
            answer = LlamaCppAdapter().chat_stream(
                messages, visible.append,
                tools=[{"type": "function", "function": {"name": "skill"}}],
                tool_handlers={"skill": load_skill},
            )

        self.assertEqual(answer, "Skill loaded.")
        self.assertEqual("".join(visible), "Skill loaded.")
        self.assertEqual(executed, [{
            "operation": "load", "skill_id": "project-planning"
        }])
        self.assertEqual(messages[1]["tool_calls"][0]["function"]["name"], "skill")
        self.assertEqual(messages[2]["role"], "tool")


if __name__ == "__main__":
    unittest.main()
