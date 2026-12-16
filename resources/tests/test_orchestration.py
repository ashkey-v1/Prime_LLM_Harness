import json
import unittest
from unittest.mock import patch

import prime_core


def make_call(step, name="list_directory", arguments=None):
    return {
        "id": f"call_{step}",
        "type": "function",
        "function": {
            "name": name,
            "arguments": json.dumps(arguments if arguments is not None else {"path": "."}),
        },
    }


def request_call():
    return make_call("route", "request_capabilities", {"groups": ["workspace"]})


class TestToolOrchestration(unittest.TestCase):
    def test_tool_round_limit_stops_unbounded_execution(self):
        responses = [{"content": "", "tool_calls": [request_call()]}]
        responses += [{"content": "", "tool_calls": [make_call(i)]} for i in range(1, 8)]
        responses.append({"content": "Task complete.", "tool_calls": []})
        messages = [
            {"role": "system", "content": "test"},
            {"role": "user", "content": "inspect my workspace"},
        ]
        with (
            patch.object(prime_core, "request_completion", side_effect=responses) as request,
            patch.object(prime_core, "execute_tool", side_effect=lambda name, args: {"ok": args}),
            patch.object(prime_core.console, "print"),
        ):
            result = prime_core.run_turn(messages)
        self.assertTrue(result)
        self.assertIn("stopped tool execution safely", messages[-1]["content"].lower())
        self.assertEqual(request.call_count, prime_core.MAX_TOOL_ROUNDS_PER_TURN)
        first_tools = {x["function"]["name"] for x in request.call_args_list[0].kwargs["tools"]}
        second_tools = {x["function"]["name"] for x in request.call_args_list[1].kwargs["tools"]}
        self.assertIn("request_capabilities", first_tools)
        self.assertIn("search_memory", first_tools)
        self.assertIn("load_skill", first_tools)
        self.assertIn("discover_skills", first_tools)
        self.assertIn("create_file", first_tools)

    def test_repeated_identical_tool_calls_are_blocked(self):
        same_call = make_call(1)
        responses = [{"content": "", "tool_calls": [request_call()]}]
        responses += [{"content": "", "tool_calls": [same_call]} for _ in range(3)]
        responses.append({"content": "Continued without repeating the action.", "tool_calls": []})
        messages = [
            {"role": "system", "content": "test"},
            {"role": "user", "content": "inspect my workspace"},
        ]
        with (
            patch.object(prime_core, "request_completion", side_effect=responses),
            patch.object(prime_core, "execute_tool", return_value={"ok": True}) as execute,
            patch.object(prime_core.console, "print"),
        ):
            result = prime_core.run_turn(messages)
        self.assertTrue(result)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(messages[-1]["content"], "Continued without repeating the action.")

    def test_simple_question_does_not_load_or_execute_capabilities(self):
        messages = [
            {"role": "system", "content": "test"},
            {"role": "user", "content": "What is a GPU?"},
        ]
        with (
            patch.object(prime_core, "request_completion", return_value={
                "content": "A GPU is a processor for parallel workloads.", "tool_calls": []
            }) as request,
            patch.object(prime_core, "execute_tool") as execute,
            patch.object(prime_core.console, "print"),
        ):
            self.assertTrue(prime_core.run_turn(messages))
        self.assertEqual(execute.call_count, 0)
        names = {x["function"]["name"] for x in request.call_args.kwargs["tools"]}
        self.assertIn("request_capabilities", names)
        self.assertIn("search_memory", names)
        self.assertIn("load_skill", names)

    def test_simple_turn_starts_with_core_tools_and_router(self):
        names = {
            x["function"]["name"]
            for x in prime_core.progressive_loader.select("what is a GPU")
        }
        self.assertIn("request_capabilities", names)
        self.assertIn("read_file", names)
        self.assertIn("search_knowledge", names)
        self.assertIn("discover_skills", names)
        self.assertIn("create_file", names)
        self.assertIn("read_project_file", names)

    def test_workspace_and_skill_groups_are_separate(self):
        current = {"request_capabilities"}
        workspace = prime_core.progressive_loader.expand(current, ["workspace"])
        workspace_names = set(workspace["tools_added"])
        self.assertIn("create_file", workspace_names)
        self.assertNotIn("load_skill", workspace_names)
        skills = prime_core.progressive_loader.expand(current, ["skills"])
        skill_names = set(skills["tools_added"])
        self.assertIn("load_skill", skill_names)
        self.assertNotIn("create_file", skill_names)

    def test_invalid_group_is_rejected(self):
        result = prime_core.progressive_loader.expand({"request_capabilities"}, ["all_tools"])
        self.assertEqual(result["error_type"], "invalid_arguments")


    def test_tool_limit_returns_a_result_for_every_call_in_a_batch(self):
        messages = [
            {"role": "system", "content": "test"},
            {"role": "user", "content": "inspect files"},
        ]
        responses = [{
            "content": "",
            "tool_calls": [
                make_call("first", "request_capabilities", {"groups": ["workspace"]}),
                make_call("second", "list_directory", {"path": "."}),
            ],
        }]
        with (
            patch.object(prime_core, "MAX_TOOL_CALLS_PER_TURN", 1),
            patch.object(prime_core, "request_completion", side_effect=responses),
            patch.object(prime_core, "execute_tool", return_value={"ok": True}) as execute,
            patch.object(prime_core.console, "print"),
        ):
            self.assertTrue(prime_core.run_turn(messages))
        self.assertEqual(execute.call_count, 0)
        tool_messages = [m for m in messages if m.get("role") == "tool"]
        self.assertEqual(len(tool_messages), 2)
        self.assertEqual(json.loads(tool_messages[1]["content"])["error_type"], "tool_limit")
        self.assertIn("stopped tool execution safely", messages[-1]["content"].lower())



if __name__ == "__main__":
    unittest.main()
