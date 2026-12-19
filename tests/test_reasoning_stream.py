import json
import unittest
from unittest.mock import patch

from prime import LlamaCppAdapter


class FakeResponse:
    def __init__(self, events):
        self.events = events

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def __iter__(self):
        return iter(self.events)


def sse(payload):
    return ("data: " + json.dumps(payload) + "\n").encode("utf-8")


class LiveReasoningStreamTests(unittest.TestCase):
    def test_native_llama_reasoning_channel_is_forwarded_separately(self):
        events = [
            sse({"choices": [{"delta": {"reasoning_content": "Let me check "}}]}),
            sse({"choices": [{"delta": {"reasoning_content": "the details.", "content": "Here is the answer."}}]}),
            b"data: [DONE]\n",
        ]
        reasoning = []
        answer = []
        with patch("prime.urlopen", return_value=FakeResponse(events)):
            result = LlamaCppAdapter().chat_stream(
                [{"role": "user", "content": "Explain this."}],
                answer.append,
                on_reasoning=reasoning.append,
            )
        self.assertEqual("".join(reasoning), "Let me check the details.")
        self.assertEqual("".join(answer), "Here is the answer.")
        self.assertEqual(result, "Here is the answer.")

    def test_inline_think_tags_split_across_chunks_are_separated(self):
        events = [
            sse({"choices": [{"delta": {"content": "<thi"}}]}),
            sse({"choices": [{"delta": {"content": "nk>thinking live</thi"}}]}),
            sse({"choices": [{"delta": {"content": "nk>Final response."}}]}),
            b"data: [DONE]\n",
        ]
        reasoning = []
        answer = []
        with patch("prime.urlopen", return_value=FakeResponse(events)):
            result = LlamaCppAdapter().chat_stream(
                [{"role": "user", "content": "Hi"}],
                answer.append,
                on_reasoning=reasoning.append,
            )
        self.assertEqual("".join(reasoning), "thinking live")
        self.assertEqual("".join(answer), "Final response.")
        self.assertEqual(result, "Final response.")

    def test_ambiguous_reasoning_and_thinking_keys_are_ignored(self):
        events = [
            sse({"choices": [{"delta": {
                "reasoning": "ambiguous duplicate",
                "thinking": "also ambiguous",
                "content": "Normal answer."
            }}]}),
            b"data: [DONE]\n",
        ]
        reasoning = []
        answer = []
        with patch("prime.urlopen", return_value=FakeResponse(events)):
            result = LlamaCppAdapter().chat_stream(
                [{"role": "user", "content": "Hi"}],
                answer.append,
                on_reasoning=reasoning.append,
            )
        self.assertEqual(reasoning, [])
        self.assertEqual("".join(answer), "Normal answer.")
        self.assertEqual(result, "Normal answer.")


if __name__ == "__main__":
    unittest.main()
