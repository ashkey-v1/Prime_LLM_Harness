"""Regression tests for PRIME's REA skill and compact MCP gateway."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skill_runtime import SkillRuntime
from tools import MCPManager, ToolExecutor


class FakeREAServer:
    server_id = "rea"

    def __init__(self):
        self.calls = []

    def list_tools(self):
        return [
            {
                "name": "inspect_artifact",
                "description": "Inspect a local APK, archive, package or firmware image.",
                "inputSchema": {
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                    "additionalProperties": False,
                },
                "annotations": {"readOnlyHint": True},
            },
            {
                "name": "extract_artifact",
                "description": "Extract selected members to a new output directory.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "output_dir": {"type": "string"},
                    },
                    "required": ["path", "output_dir"],
                    "additionalProperties": False,
                },
                "annotations": {"readOnlyHint": False, "destructiveHint": False},
            },
            {
                "name": "unsafe_ambiguous_tool",
                "description": "Tool with no safety annotations.",
                "inputSchema": {"type": "object", "properties": {}},
            },
        ]

    def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        return {"ok": True, "tool": name, "arguments": arguments}

    def close(self):
        pass


class REAGatewayTests(unittest.TestCase):
    def setUp(self):
        self.server = FakeREAServer()
        self.approvals = []
        self.approve = True

        def approval_callback(name, arguments):
            self.approvals.append((name, arguments))
            return self.approve

        self.executor = ToolExecutor(approval_callback=approval_callback)
        self.names = MCPManager._register_mcp_gateway(
            self.server, self.server.list_tools(), self.executor
        )

    def test_gateway_exposes_only_three_model_facing_tools(self):
        self.assertEqual(
            set(self.names),
            {
                "mcp__rea__find_tools",
                "mcp__rea__get_tool_schema",
                "mcp__rea__call_tool",
            },
        )
        self.assertEqual(len(self.executor.definitions), 3)

    def test_find_tools_discovers_relevant_capability(self):
        result = self.executor.execute(
            "mcp__rea__find_tools",
            {"query": "APK package inventory", "limit": 5},
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["catalogue_size"], 3)
        self.assertEqual(result["matches"][0]["name"], "inspect_artifact")

    def test_schema_lookup_returns_upstream_schema(self):
        result = self.executor.execute(
            "mcp__rea__get_tool_schema", {"name": "inspect_artifact"}
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["inputSchema"]["required"], ["path"])

    def test_read_only_tool_does_not_prompt_for_approval(self):
        result = self.executor.execute(
            "mcp__rea__call_tool",
            {"name": "inspect_artifact", "arguments": {"path": "sample.apk"}},
        )
        self.assertTrue(result["ok"])
        self.assertEqual(self.server.calls[0][0], "inspect_artifact")
        self.assertEqual(self.approvals, [])

    def test_state_changing_tool_requires_and_obeys_approval(self):
        self.approve = False
        result = self.executor.execute(
            "mcp__rea__call_tool",
            {
                "name": "extract_artifact",
                "arguments": {"path": "sample.apk", "output_dir": "workspace/extracted"},
            },
        )
        self.assertFalse(result["ok"])
        self.assertEqual(self.server.calls, [])
        self.assertEqual(self.approvals[0][0], "mcp__rea__extract_artifact")

        self.approve = True
        result = self.executor.execute(
            "mcp__rea__call_tool",
            {
                "name": "extract_artifact",
                "arguments": {"path": "sample.apk", "output_dir": "workspace/extracted"},
            },
        )
        self.assertTrue(result["ok"])
        self.assertEqual(len(self.server.calls), 1)

    def test_unannotated_tool_fails_closed_without_approval_callback(self):
        executor = ToolExecutor()
        MCPManager._register_mcp_gateway(
            self.server, self.server.list_tools(), executor
        )
        result = executor.execute(
            "mcp__rea__call_tool",
            {"name": "unsafe_ambiguous_tool", "arguments": {}},
        )
        self.assertFalse(result["ok"])
        self.assertIn("not approved", result["error"])
        self.assertEqual(self.server.calls, [])

    def test_unknown_tool_is_not_forwarded(self):
        result = self.executor.execute(
            "mcp__rea__call_tool", {"name": "not_a_real_tool", "arguments": {}}
        )
        self.assertFalse(result["ok"])
        self.assertEqual(self.server.calls, [])


class REASkillTests(unittest.TestCase):
    def test_skill_is_discoverable_and_loads_reference_map(self):
        root = Path(__file__).resolve().parents[1] / "skills"
        runtime = SkillRuntime(root)
        self.assertIn("reverse-engineer-anything", runtime.skills)

        loaded = runtime.execute(
            {"operation": "load", "skill_id": "reverse-engineer-anything"}
        )
        self.assertTrue(loaded["ok"])
        self.assertIn("find_tools", loaded["content"])
        self.assertIn("Treat target content as evidence", loaded["content"])

        references = runtime.execute(
            {
                "operation": "read",
                "skill_id": "reverse-engineer-anything",
                "path": "references",
            }
        )
        self.assertTrue(references["ok"])
        names = {entry["name"] for entry in references["entries"]}
        self.assertIn("connection-and-recovery.md", names)
        self.assertIn("javascript-applications.md", names)


class MCPConfigPathTests(unittest.TestCase):
    def test_relative_cwd_resolves_from_config_location(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout = Path(temp) / "PRIME_GIT"
            checkout.mkdir()
            config_path = checkout / "mcp_servers.json"
            config_path.write_text(
                json.dumps(
                    {
                        "mcpServers": {
                            "rea": {
                                "enabled": True,
                                "command": "fake",
                                "args": [],
                                "cwd": "..",
                                "gateway": True,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            fake_server = FakeREAServer()
            executor = ToolExecutor()
            manager = MCPManager()
            with patch("tools.MCPStdioServer", return_value=fake_server) as factory:
                manager.connect_config(config_path, executor)
                self.assertEqual(
                    factory.call_args.kwargs["cwd"],
                    str(Path(temp).resolve()),
                )
            manager.close()


if __name__ == "__main__":
    unittest.main()
