import unittest
from unittest.mock import patch
import json

import prime_core


class RuntimeArchitectureTests(unittest.TestCase):
    def test_agent_loop_has_a_hard_per_turn_safety_limit(self):
        def make_call(step, name="list_directory", arguments=None):
            return {
                "id": f"call_{step}",
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": json.dumps(arguments if arguments is not None else {"path": "."}),
                },
            }

        route = make_call("route", "request_capabilities", {"groups": ["workspace"]})
        responses = [{"content": "", "tool_calls": [route]}]
        responses.extend({"content": "", "tool_calls": [make_call(i)]} for i in range(70))
        responses.append({"content": "Finished after 70 tool rounds.", "tool_calls": []})
        messages = [
            {"role": "system", "content": "test"},
            {"role": "user", "content": "perform a long task"},
        ]

        with (
            patch.object(prime_core, "request_completion", side_effect=responses) as request,
            patch.object(prime_core, "execute_tool", return_value={"ok": True}),
            patch.object(prime_core.console, "print"),
        ):
            self.assertTrue(prime_core.run_turn(messages))

        self.assertEqual(request.call_count, prime_core.MAX_TOOL_ROUNDS_PER_TURN)
        self.assertIn("stopped tool execution safely", messages[-1]["content"].lower())

    def test_memory_and_progressive_capability_loading_remain_available(self):
        initial = prime_core.progressive_loader.initial_tools()
        initial_names = {item["function"]["name"] for item in initial}
        self.assertIn("request_capabilities", initial_names)
        self.assertIn("search_memory", initial_names)
        self.assertIn("load_skill", initial_names)
        expanded = prime_core.progressive_loader.expand({"request_capabilities"}, ["coding"])
        self.assertIn("read_project_file", expanded["tools_added"])
        self.assertIn("search_code", expanded["tools_added"])
        self.assertIsNotNone(prime_core.memory)
        self.assertIsNotNone(prime_core.knowledge)


if __name__ == "__main__":
    unittest.main()
