import json
import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

from tools import MCPManager, MCPStdioServer, ToolExecutor


class FakeMCPServer:
    def __init__(self, server_id, *args, **kwargs):
        self.server_id = server_id
        self.calls = []
        self.closed = False

    def list_tools(self):
        return [
            {
                "name": "search",
                "description": "Search records.",
                "inputSchema": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                },
                "annotations": {"readOnlyHint": True},
            },
            {
                "name": "send_message",
                "description": "Send a message.",
                "inputSchema": {"type": "object", "properties": {}},
            },
        ]

    def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        return {"ok": True, "server": self.server_id, "tool": name}

    def close(self):
        self.closed = True


class ToolExecutorTests(unittest.TestCase):
    def test_register_and_execute_native_tool(self):
        executor = ToolExecutor()
        definition = {
            "type": "function",
            "function": {
                "name": "hello",
                "description": "Say hello.",
                "parameters": {"type": "object", "properties": {}},
            },
        }
        executor.register(definition, lambda args: {"ok": True, "message": "hello"})
        self.assertEqual(executor.definitions, [definition])
        self.assertEqual(executor.handlers["hello"]({}), {
            "ok": True, "message": "hello"
        })

    def test_duplicate_and_invalid_tool_names_are_rejected(self):
        executor = ToolExecutor()
        definition = {"type": "function", "function": {"name": "same"}}
        executor.register(definition, lambda args: {})
        with self.assertRaisesRegex(ValueError, "already registered"):
            executor.register(definition, lambda args: {})
        with self.assertRaisesRegex(ValueError, "Tool names"):
            executor.register(
                {"type": "function", "function": {"name": "bad name"}},
                lambda args: {},
            )

    def test_approval_is_enforced_before_handler_runs(self):
        calls = []
        executor = ToolExecutor(approval_callback=lambda name, args: False)
        executor.register(
            {"type": "function", "function": {"name": "write"}},
            lambda args: calls.append(args) or {"ok": True},
            requires_approval=True,
        )
        result = executor.execute("write", {"value": 1})
        self.assertFalse(result["ok"])
        self.assertIn("not approved", result["error"])
        self.assertEqual(calls, [])

    def test_mcp_tools_are_namespaced_and_mutating_tools_require_approval(self):
        server = FakeMCPServer("mail")
        approvals = []
        executor = ToolExecutor(approval_callback=lambda name, args: approvals.append(name) or True)
        MCPManager._register_mcp_tool(server, server.list_tools()[0], executor)
        MCPManager._register_mcp_tool(server, server.list_tools()[1], executor)

        self.assertEqual(
            [item["function"]["name"] for item in executor.definitions],
            ["mcp__mail__search", "mcp__mail__send_message"],
        )
        search = executor.execute("mcp__mail__search", {"query": "status"})
        self.assertTrue(search["ok"])
        self.assertEqual(approvals, [])
        sent = executor.execute("mcp__mail__send_message", {"to": "user"})
        self.assertTrue(sent["ok"])
        self.assertEqual(approvals, ["mcp__mail__send_message"])
        self.assertEqual(server.calls, [
            ("search", {"query": "status"}),
            ("send_message", {"to": "user"}),
        ])

    def test_stdio_server_initialize_list_and_call_round_trip(self):
        server_code = r"""
import json, sys
for line in sys.stdin:
    message = json.loads(line)
    method = message.get("method")
    if method == "exit":
        break
    if "id" not in message:
        continue
    if method == "initialize":
        result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                  "serverInfo": {"name": "test", "version": "1"}}
    elif method == "tools/list":
        result = {"tools": [{"name": "ping", "inputSchema": {"type": "object"}}]}
    elif method == "tools/call":
        result = {"content": [{"type": "text", "text": "pong"}]}
    else:
        result = {}
    print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "result": result}), flush=True)
"""
        server = MCPStdioServer("test", sys.executable, ["-u", "-c", server_code])
        try:
            self.assertEqual(server.list_tools()[0]["name"], "ping")
            result = server.call_tool("ping", {})
            self.assertTrue(result["ok"])
            self.assertEqual(result["content"][0]["text"], "pong")
        finally:
            server.close()

    def test_mcp_config_connects_each_enabled_server_and_reports_failures(self):
        executor = ToolExecutor(approval_callback=lambda name, args: True)
        manager = MCPManager()
        with tempfile.TemporaryDirectory() as folder:
            config = Path(folder) / "mcp_servers.json"
            config.write_text(json.dumps({
                "mcpServers": {
                    "mail": {"command": "fake", "args": []},
                    "disabled": {"enabled": False, "command": "fake"},
                }
            }), encoding="utf-8")
            with patch("tools.MCPStdioServer", FakeMCPServer):
                manager.connect_config(config, executor)
        self.assertEqual(list(manager.servers), ["mail"])
        self.assertEqual(len(executor.definitions), 2)
        manager.close()
        self.assertTrue(manager.servers == {})


if __name__ == "__main__":
    unittest.main()
