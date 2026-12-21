"""Minimal native + MCP tool execution for PRIME V2.

llama.cpp owns model-side tool selection. This module only exposes schemas,
executes the selected handler, applies approval policy, and returns results.
MCP currently supports local stdio servers.
"""
from __future__ import annotations

import json
import os
import queue
import re
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable


class ToolExecutionError(RuntimeError):
    """A tool could not be registered or executed."""


class ToolExecutor:
    """One flat list of model-visible tools and their execution handlers."""

    def __init__(self, approval_callback: Callable[[str, dict[str, Any]], bool] | None = None):
        self.approval_callback = approval_callback
        self._definitions: dict[str, dict[str, Any]] = {}
        self._handlers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {}
        self._approval: dict[str, bool] = {}

    @property
    def definitions(self) -> list[dict[str, Any]]:
        return list(self._definitions.values())

    def requires_approval(self, name: str) -> bool:
        return self._approval.get(name, False)

    @property
    def handlers(self) -> dict[str, Callable[[dict[str, Any]], dict[str, Any]]]:
        return {name: (lambda args, n=name: self.execute(n, args))
                for name in self._handlers}

    def register(
        self,
        definition: dict[str, Any],
        handler: Callable[[dict[str, Any]], dict[str, Any]],
        *,
        requires_approval: bool = False,
    ) -> None:
        function = definition.get("function", {})
        name = function.get("name")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name):
            raise ValueError("Tool names must contain 1-64 letters, numbers, underscores or hyphens.")
        if name in self._definitions:
            raise ValueError(f"Tool already registered: {name}")
        if not callable(handler):
            raise TypeError("Tool handler must be callable.")
        self._definitions[name] = definition
        self._handlers[name] = handler
        self._approval[name] = bool(requires_approval)

    def unregister(self, name: str) -> None:
        self._definitions.pop(name, None)
        self._handlers.pop(name, None)
        self._approval.pop(name, None)

    def execute(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name not in self._handlers:
            return {"ok": False, "error": f"Unknown tool: {name}"}
        if not isinstance(arguments, dict):
            return {"ok": False, "error": "Tool arguments must be a JSON object."}
        if self._approval[name]:
            if self.approval_callback is None or not self.approval_callback(name, arguments):
                return {"ok": False, "error": "Execution was not approved by the user."}
        try:
            result = self._handlers[name](arguments)
            if isinstance(result, dict):
                return result
            return {"ok": True, "result": result}
        except Exception as exc:
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


class MCPStdioServer:
    """Small synchronous JSON-RPC client for one MCP stdio server."""

    PROTOCOL_VERSION = "2025-06-18"

    def __init__(
        self,
        server_id: str,
        command: str,
        args: list[str] | None = None,
        *,
        env: dict[str, str] | None = None,
        cwd: str | None = None,
        timeout: float = 15.0,
    ):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", server_id):
            raise ValueError("MCP server IDs must be 1-32 letters, numbers, underscores or hyphens.")
        if not isinstance(command, str) or not command.strip():
            raise ValueError("MCP server command must be a non-empty string.")
        if args is not None and (not isinstance(args, list) or not all(isinstance(x, str) for x in args)):
            raise ValueError("MCP server args must be a list of strings.")
        if env is not None and (not isinstance(env, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in env.items()
        )):
            raise ValueError("MCP server env must be a string-to-string object.")

        if timeout <= 0:
            raise ValueError("MCP request timeout must be positive.")
        self.server_id = server_id
        self.timeout = timeout
        process_env = os.environ.copy()
        process_env.update(env or {})
        self.process = subprocess.Popen(
            [command, *(args or [])],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=None,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            cwd=cwd,
            env=process_env,
        )
        self._responses: queue.Queue[dict[str, Any] | Exception] = queue.Queue()
        self._write_lock = threading.Lock()
        self._next_id = 1
        self._reader = threading.Thread(target=self._read_stdout, daemon=True)
        self._reader.start()
        self._request("initialize", {
            "protocolVersion": self.PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "PRIME V2", "version": "2.0"},
        })
        self._notify("notifications/initialized", {})

    def _read_stdout(self) -> None:
        try:
            assert self.process.stdout is not None
            for line in self.process.stdout:
                line = line.strip()
                if not line:
                    continue
                try:
                    message = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(message, dict) and "id" in message and (
                    "result" in message or "error" in message
                ):
                    self._responses.put(message)
        except Exception as exc:
            self._responses.put(exc)
        finally:
            self._responses.put(ToolExecutionError(
                f"MCP server {self.server_id} closed its output."
            ))

    def _send(self, message: dict[str, Any]) -> None:
        if self.process.poll() is not None:
            raise ToolExecutionError(f"MCP server {self.server_id} is not running.")
        assert self.process.stdin is not None
        with self._write_lock:
            self.process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
            self.process.stdin.flush()

    def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        request_id = self._next_id
        self._next_id += 1
        self._send({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
        deadline = time.monotonic() + self.timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ToolExecutionError(f"MCP request timed out: {method}")
            try:
                response = self._responses.get(timeout=remaining)
            except queue.Empty as exc:
                raise ToolExecutionError(f"MCP request timed out: {method}") from exc
            if isinstance(response, Exception):
                raise ToolExecutionError(str(response))
            if response.get("id") != request_id:
                continue
            if response.get("error"):
                error = response["error"]
                raise ToolExecutionError(
                    f"MCP {method} failed: {error.get('message', error)}"
                )
            result = response.get("result", {})
            if not isinstance(result, dict):
                raise ToolExecutionError(f"MCP {method} returned an invalid result.")
            return result

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    def list_tools(self) -> list[dict[str, Any]]:
        tools: list[dict[str, Any]] = []
        cursor = None
        seen_cursors: set[str] = set()
        while True:
            params = {"cursor": cursor} if cursor else {}
            result = self._request("tools/list", params)
            page = result.get("tools", [])
            if not isinstance(page, list):
                raise ToolExecutionError("MCP tools/list returned an invalid tools list.")
            tools.extend(page)
            cursor = result.get("nextCursor")
            if not cursor:
                return tools
            if not isinstance(cursor, str) or cursor in seen_cursors:
                raise ToolExecutionError("MCP tools/list returned an invalid pagination cursor.")
            seen_cursors.add(cursor)

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content", [])
        structured = result.get("structuredContent")
        return {
            "ok": not bool(result.get("isError", False)),
            "server": self.server_id,
            "tool": name,
            "content": content,
            **({"structuredContent": structured} if structured is not None else {}),
            **({"error": "MCP tool reported an execution error."} if result.get("isError") else {}),
        }

    def close(self) -> None:
        if self.process.poll() is not None:
            return
        try:
            self._notify("exit", {})
        except Exception:
            pass
        try:
            self.process.terminate()
            self.process.wait(timeout=2)
        except Exception:
            self.process.kill()
            try:
                self.process.wait(timeout=2)
            except Exception:
                pass
        for stream in (self.process.stdin, self.process.stdout):
            if stream is not None:
                try:
                    stream.close()
                except Exception:
                    pass
        if self._reader.is_alive():
            self._reader.join(timeout=1)


class MCPManager:
    """Loads explicitly configured MCP stdio servers and exposes their tools."""

    def __init__(self):
        self.servers: dict[str, MCPStdioServer] = {}
        self.errors: dict[str, str] = {}

    def connect_config(self, config_path: str | Path, executor: ToolExecutor) -> None:
        path = Path(config_path).expanduser().resolve()
        if not path.is_file():
            return
        config = json.loads(path.read_text(encoding="utf-8"))
        servers = config.get("mcpServers", {})
        if not isinstance(servers, dict):
            raise ValueError("mcp_servers.json must contain an object named 'mcpServers'.")
        for server_id, settings in servers.items():
            if not isinstance(settings, dict) or settings.get("enabled", True) is False:
                continue
            registered: list[str] = []
            server: MCPStdioServer | None = None
            try:
                cwd_value = settings.get("cwd")
                if cwd_value is not None and not isinstance(cwd_value, str):
                    raise ValueError(f"MCP server {server_id} cwd must be a string.")
                cwd = None
                if isinstance(cwd_value, str) and cwd_value.strip():
                    cwd_path = Path(cwd_value).expanduser()
                    if not cwd_path.is_absolute():
                        cwd_path = path.parent / cwd_path
                    cwd = str(cwd_path.resolve())

                server = MCPStdioServer(
                    server_id,
                    settings.get("command", ""),
                    settings.get("args", []),
                    env=settings.get("env"),
                    cwd=cwd,
                    timeout=float(settings.get("timeout", 15.0)),
                )
                server_tools = server.list_tools()
                if settings.get("gateway", False):
                    registered.extend(self._register_mcp_gateway(
                        server, server_tools, executor
                    ))
                else:
                    for item in server_tools:
                        registered.append(self._register_mcp_tool(server, item, executor))
                self.servers[server_id] = server
            except Exception as exc:
                self.errors[server_id] = f"{type(exc).__name__}: {exc}"
                for tool_name in registered:
                    executor.unregister(tool_name)
                if server is not None:
                    server.close()

    @staticmethod
    def _register_mcp_tool(
        server: MCPStdioServer, item: dict[str, Any], executor: ToolExecutor
    ) -> str:
        original_name = item.get("name")
        if not isinstance(original_name, str) or not original_name.strip():
            raise ValueError("MCP server exposed a tool without a valid name.")
        safe_server = re.sub(r"[^A-Za-z0-9_-]", "_", server.server_id)
        safe_tool = re.sub(r"[^A-Za-z0-9_-]", "_", original_name)
        exposed_name = f"mcp__{safe_server}__{safe_tool}"
        description = item.get("description") or f"MCP tool {original_name} from {server.server_id}."
        schema = item.get("inputSchema") or {
            "type": "object", "properties": {}, "additionalProperties": True
        }
        if not isinstance(schema, dict):
            raise ValueError(f"Invalid input schema for MCP tool {original_name}.")
        definition = {"type": "function", "function": {
            "name": exposed_name,
            "description": str(description)[:4000],
            "parameters": schema,
        }}
        annotations = item.get("annotations") or {}
        read_only = annotations.get("readOnlyHint") is True
        requires_approval = not read_only or annotations.get("destructiveHint") is True
        executor.register(
            definition,
            lambda arguments, s=server, n=original_name: s.call_tool(n, arguments),
            requires_approval=requires_approval,
        )
        return exposed_name

    @staticmethod
    def _register_mcp_gateway(
        server: MCPStdioServer,
        items: list[dict[str, Any]],
        executor: ToolExecutor,
    ) -> list[str]:
        """Expose a large MCP catalogue through three context-light discovery tools."""
        catalogue = {
            item["name"]: item for item in items
            if isinstance(item, dict)
            and isinstance(item.get("name"), str)
            and item["name"].strip()
        }
        safe_server = re.sub(r"[^A-Za-z0-9_-]", "_", server.server_id)
        prefix = f"mcp__{safe_server}__"

        def register(name: str, description: str, schema: dict[str, Any],
                     handler: Callable[[dict[str, Any]], dict[str, Any]]) -> str:
            exposed = prefix + name
            executor.register(
                {"type": "function", "function": {
                    "name": exposed,
                    "description": description,
                    "parameters": schema,
                }},
                handler,
                requires_approval=False,
            )
            return exposed

        find_schema = {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search REA tool names and descriptions."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 10},
            },
            "required": ["query"],
            "additionalProperties": False,
        }
        schema_schema = {
            "type": "object",
            "properties": {"name": {"type": "string", "description": "Exact REA tool name returned by find_tools."}},
            "required": ["name"],
            "additionalProperties": False,
        }
        call_schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Exact REA tool name."},
                "arguments": {"type": "object", "description": "Arguments matching the schema returned by get_tool_schema.", "additionalProperties": True},
            },
            "required": ["name", "arguments"],
            "additionalProperties": False,
        }

        def find_tools(args: dict[str, Any]) -> dict[str, Any]:
            query = args.get("query")
            if not isinstance(query, str) or not query.strip():
                return {"ok": False, "error": "query must be a non-empty string."}
            terms = [term.casefold() for term in query.split() if term]
            limit = args.get("limit", 10)
            if not isinstance(limit, int) or isinstance(limit, bool):
                limit = 10
            limit = max(1, min(20, limit))
            ranked = []
            for name, item in catalogue.items():
                description = str(item.get("description") or "")
                haystack = f"{name} {description}".casefold()
                score = sum(3 if term in name.casefold() else 1 for term in terms if term in haystack)
                if score:
                    ranked.append((score, name, description, item.get("annotations") or {}))
            ranked.sort(key=lambda row: (-row[0], row[1]))
            return {
                "ok": True,
                "server": server.server_id,
                "catalogue_size": len(catalogue),
                "matches": [
                    {"name": name, "description": description[:1200], "annotations": annotations}
                    for _, name, description, annotations in ranked[:limit]
                ],
                "more_matches": max(0, len(ranked) - limit),
            }

        def get_tool_schema(args: dict[str, Any]) -> dict[str, Any]:
            name = args.get("name")
            item = catalogue.get(name) if isinstance(name, str) else None
            if item is None:
                return {"ok": False, "error": f"Unknown REA tool: {name!r}. Search with find_tools first."}
            return {
                "ok": True,
                "name": name,
                "description": str(item.get("description") or ""),
                "inputSchema": item.get("inputSchema") or {
                    "type": "object", "properties": {}, "additionalProperties": True
                },
                "annotations": item.get("annotations") or {},
            }

        def call_tool(args: dict[str, Any]) -> dict[str, Any]:
            name, tool_args = args.get("name"), args.get("arguments")
            if not isinstance(name, str) or name not in catalogue:
                return {"ok": False, "error": f"Unknown REA tool: {name!r}. Search with find_tools first."}
            if not isinstance(tool_args, dict):
                return {"ok": False, "error": "arguments must be a JSON object."}
            annotations = catalogue[name].get("annotations") or {}
            read_only = annotations.get("readOnlyHint") is True
            needs_approval = not read_only or annotations.get("destructiveHint") is True
            if needs_approval:
                approval_name = prefix + re.sub(r"[^A-Za-z0-9_-]", "_", name)
                if executor.approval_callback is None or not executor.approval_callback(
                    approval_name, tool_args
                ):
                    return {"ok": False, "error": "Execution was not approved by the user."}
            return server.call_tool(name, tool_args)

        names = [
            register("find_tools", "Search REA's complete tool catalogue by capability. Use this first to discover the exact tool for the target; only matching tools are returned, keeping PRIME's model context small.", find_schema, find_tools),
            register("get_tool_schema", "Get the exact input schema and safety annotations for one REA tool before calling it.", schema_schema, get_tool_schema),
            register("call_tool", "Execute one discovered REA tool using its exact schema. Read-only tools follow their REA annotations; state-changing, runtime, destructive or unannotated tools require PRIME's normal user approval.", call_schema, call_tool),
        ]
        return names

    def close(self) -> None:
        for server in list(self.servers.values()):
            server.close()
        self.servers.clear()
