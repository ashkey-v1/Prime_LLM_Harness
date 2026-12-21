"""PRIME V2 conversation runtime and OpenAI-compatible llama.cpp adapter."""
from __future__ import annotations

import json
import re
from typing import Any, Callable
import threading
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    from .automatic_memory import AutomaticMemory
    from .skill_runtime import SKILL_TOOL, SkillRuntime
    from .tools import ToolExecutor
    from .memory import (
        DuplicateWorkMemoryError,
        MemoryLifecycle,
        MemoryNotFoundError,
    )
except ImportError:
    from automatic_memory import AutomaticMemory
    from skill_runtime import SKILL_TOOL, SkillRuntime
    from tools import ToolExecutor
    from memory import (
        DuplicateWorkMemoryError,
        MemoryLifecycle,
        MemoryNotFoundError,
    )


ACTIVE_MEMORY_HEADER = "ACTIVE MEMORY (use only when relevant):"

MEMORY_TOOL = {
    "type": "function",
    "function": {
        "name": "memory",
        "description": "Store, update, and retrieve user memory.",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["store", "update", "retrieve"],
                    "description": "The memory operation to perform.",
                },
                "domain": {
                    "type": "string",
                    "enum": ["personal", "work"],
                    "description": "Whether the memory is personal or project/work related.",
                },
                "memory_type": {
                    "type": "string",
                    "description": "A concise memory category, such as preference or project.",
                },
                "subject": {
                    "type": "string",
                    "description": "The specific person, preference, project, or topic.",
                },
                "content": {
                    "type": "object",
                    "description": "Structured memory content. Include a short summary when useful.",
                    "additionalProperties": True,
                },
                "memory_id": {
                    "type": "string",
                    "description": "Exact ID of an existing memory to update.",
                },
                "expected_revision": {
                    "type": "integer",
                    "description": "Revision returned by retrieval; required for safe updates.",
                },
                "change_summary": {
                    "type": "string",
                    "description": "Brief explanation of the update.",
                },
                "query": {
                    "type": "string",
                    "description": "Words or topic to search for in existing memories.",
                },
                "stage": {
                    "type": "string",
                    "enum": ["active", "extended"],
                    "description": "Retrieve compact active summaries or detailed extended records.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of records to return, up to 10.",
                },
            },
            "required": ["operation"],
            "additionalProperties": False,
        },
    },
}


class ConversationSession:
    """Owns conversation history and executes model-requested memory operations."""

    def __init__(
        self,
        *,
        memory: MemoryLifecycle,
        system_prompt: str,
        stream_call: Callable[..., str] | None = None,
        skills: SkillRuntime | None = None,
        tool_executor: ToolExecutor | None = None,
    ) -> None:
        if not isinstance(system_prompt, str) or not system_prompt.strip():
            raise ValueError("system_prompt must not be empty.")
        self.stream_call = stream_call
        self.skills = skills
        self.tool_executor = tool_executor or ToolExecutor()
        self.tool_executor.register(MEMORY_TOOL, self.execute_memory_tool)
        if skills:
            self.tool_executor.register(SKILL_TOOL, self.execute_skill_tool)
        self.memory = memory
        self.automatic_memory = AutomaticMemory(memory.store, memory, memory.model_call)
        self.memory_capture_error = None
        self.system_prompt = system_prompt.strip()
        self.messages: list[dict[str, Any]] = []
        self.active_context = self.memory.load_active_context()

    def _system_message(self) -> dict[str, str]:
        sections = [self.system_prompt]
        summaries = [
            f"- {item['domain']}: {item['content'].get('summary', '')}"
            for item in self.active_context
            if item.get("content", {}).get("summary")
        ]
        if summaries:
            sections.extend([ACTIVE_MEMORY_HEADER, *summaries])
        if self.skills:
            sections.extend(["AVAILABLE SKILLS (select only when useful; load on demand):", self.skills.catalogue_text()])
        return {"role": "system", "content": "\n\n".join(sections)}

    def execute_memory_tool(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Validate and execute one model-requested memory operation."""
        if not isinstance(arguments, dict):
            raise ValueError("Memory tool arguments must be a JSON object.")
        operation = arguments.get("operation")

        if operation == "store":
            required = ("domain", "memory_type", "subject", "content")
            if any(key not in arguments for key in required):
                raise ValueError("Store requires domain, memory_type, subject, and content.")
            if not isinstance(arguments["content"], dict) or not arguments["content"]:
                raise ValueError("content must be a non-empty JSON object.")
            try:
                record = self.memory.store_memory(
                    domain=arguments["domain"],
                    memory_type=arguments["memory_type"],
                    subject=arguments["subject"],
                    content=arguments["content"],
                    source="conversation",
                )
                summary_warning = None
            except DuplicateWorkMemoryError as exc:
                return {
                    "ok": False,
                    "error": str(exc),
                    "existing": exc.existing,
                }
            except Exception as exc:
                # A lifecycle summary refresh can fail after SQLite committed.
                # Read back the exact record before deciding whether the write failed.
                matches = self.memory.store.retrieve_memory(
                    stage="extended",
                    domain=arguments["domain"],
                    memory_type=arguments["memory_type"],
                    subject=arguments["subject"],
                    limit=1,
                )
                record = matches[0] if matches else None
                if not record or record["content"] != arguments["content"]:
                    raise
                summary_warning = f"Stored, but active-summary refresh failed: {exc}"
            stored = next(
                (item for item in self.memory.store.retrieve_memory(stage="extended")
                 if item["id"] == record["id"] and item["revision"] == record["revision"]),
                None,
            )
            if stored is None:
                raise RuntimeError("Memory write could not be verified.")
            self.active_context = self.memory.store.retrieve_memory(stage="active")
            result = {"ok": True, "operation": "store", "record": stored}
            if summary_warning:
                result["warning"] = summary_warning
            return result

        if operation == "update":
            required = ("memory_id", "expected_revision", "content", "change_summary")
            if any(key not in arguments for key in required):
                raise ValueError(
                    "Update requires memory_id, expected_revision, content, and change_summary."
                )
            memory_id = arguments["memory_id"]
            if not isinstance(memory_id, str) or not memory_id.startswith("mem_"):
                raise ValueError("Only an existing extended-memory ID can be updated.")
            if type(arguments["expected_revision"]) is not int or arguments["expected_revision"] < 1:
                raise ValueError("expected_revision must be a positive integer.")
            if not isinstance(arguments["content"], dict) or not arguments["content"]:
                raise ValueError("content must be a non-empty JSON object.")
            current = next(
                (item for item in self.memory.store.retrieve_memory(stage="extended")
                 if item["id"] == memory_id),
                None,
            )
            if current is None:
                raise MemoryNotFoundError(f"Memory not found: {memory_id}")
            if current["revision"] != arguments["expected_revision"]:
                raise ValueError(
                    f"Revision conflict: current revision is {current['revision']}."
                )
            try:
                updated = self.memory.update_memory(
                    memory_id=memory_id,
                    content=arguments["content"],
                    expected_revision=arguments["expected_revision"],
                    change_summary=arguments["change_summary"],
                    source="conversation",
                )
                summary_warning = None
            except Exception as exc:
                persisted = next(
                    (item for item in self.memory.store.retrieve_memory(stage="extended")
                     if item["id"] == memory_id),
                    None,
                )
                if (
                    persisted is None
                    or persisted["revision"] != arguments["expected_revision"] + 1
                    or persisted["content"] != arguments["content"]
                ):
                    raise
                updated = persisted
                summary_warning = f"Updated, but active-summary refresh failed: {exc}"
            verified = next(
                (item for item in self.memory.store.retrieve_memory(stage="extended")
                 if item["id"] == memory_id and item["revision"] == updated["revision"]),
                None,
            )
            if verified is None:
                raise RuntimeError("Memory update could not be verified.")
            self.active_context = self.memory.store.retrieve_memory(stage="active")
            result = {"ok": True, "operation": "update", "record": verified}
            if summary_warning:
                result["warning"] = summary_warning
            return result

        if operation == "retrieve":
            stage = arguments.get("stage", "extended")
            query = arguments.get("query")
            domain = arguments.get("domain")
            memory_type = arguments.get("memory_type")
            subject = arguments.get("subject")
            limit = arguments.get("limit", 5)
            if stage not in {"active", "extended"}:
                raise ValueError("stage must be active or extended.")
            if query is not None and (not isinstance(query, str) or not query.strip()):
                raise ValueError("query must be a non-empty string when supplied.")
            if domain is not None and domain not in {"personal", "work"}:
                raise ValueError("domain must be personal or work.")
            if memory_type is not None and (not isinstance(memory_type, str) or not memory_type.strip()):
                raise ValueError("memory_type must be a non-empty string when supplied.")
            if subject is not None and (not isinstance(subject, str) or not subject.strip()):
                raise ValueError("subject must be a non-empty string when supplied.")
            if type(limit) is not int or not 1 <= limit <= 10:
                raise ValueError("limit must be an integer from 1 to 10.")
            records = self.memory.store.retrieve_memory(
                stage=stage, query=query, domain=domain,
                memory_type=memory_type, subject=subject, limit=limit
            )
            return {"ok": True, "operation": "retrieve", "records": records}

        raise ValueError("operation must be store, update, or retrieve.")

    def execute_skill_tool(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Read one indexed skill manual or one mapped resource."""
        if self.skills is None:
            raise RuntimeError("Skill library is not configured.")
        return self.skills.execute(arguments)

    def send_stream(
        self,
        user_text: str,
        on_delta: Callable[[str], None],
        on_tool: Callable[[str, dict[str, Any], dict[str, Any]], None] | None = None,
        on_reasoning: Callable[[str], None] | None = None,
    ) -> str:
        """Stream a response while allowing llama.cpp tool calls to execute."""
        if not callable(self.stream_call):
            raise RuntimeError("No streaming model callback is configured.")
        if not isinstance(user_text, str) or not user_text.strip():
            raise ValueError("user_text must not be empty.")
        if not callable(on_delta):
            raise TypeError("on_delta must be callable.")

        self.messages.append({"role": "user", "content": user_text.strip()})
        request_messages: list[dict[str, Any]] = [self._system_message(), *self.messages]
        try:
            answer = self.stream_call(
                request_messages,
                on_delta,
                on_reasoning=on_reasoning,
                tools=self.tool_executor.definitions,
                tool_handlers=self.tool_executor.handlers,
                on_tool=on_tool,
            )
            if not isinstance(answer, str) or not answer.strip():
                raise TypeError("The chat model returned an empty response.")
        except BaseException:
            # KeyboardInterrupt must also roll back an unanswered turn.
            # Keep successful tool-call exchanges in history if a later model
            # round fails; otherwise discard the unanswered user turn.
            if any(message.get("role") == "tool" for message in request_messages):
                self.messages = request_messages[1:]
                self.active_context = self.memory.store.retrieve_memory(stage="active")
            else:
                self.messages.pop()
            raise

        self.messages = request_messages[1:]
        self.active_context = self.memory.store.retrieve_memory(stage="active")
        try:
            self.automatic_memory.record_turn(user_text, answer)
            self.memory_capture_error = None
        except Exception as exc:
            # Memory capture must never turn a successful response into a chat failure.
            self.memory_capture_error = f"{type(exc).__name__}: {exc}"
        return answer.strip()

    def clear_conversation(self) -> None:
        """Clear chat history without deleting persistent memory."""
        self.messages.clear()


class LlamaCppError(RuntimeError):
    """Raised when the local llama.cpp API cannot complete a request."""


class GenerationCancelled(LlamaCppError):
    """Raised when the active response stream is deliberately interrupted."""


class _ThinkTagStream:
    """Separates inline <think>...</think> text without buffering the full stream."""

    OPEN = "<think>"
    CLOSE = "</think>"

    def __init__(
        self,
        on_text: Callable[[str], None],
        on_reasoning: Callable[[str], None] | None,
    ) -> None:
        self.on_text = on_text
        self.on_reasoning = on_reasoning
        self.in_think = False
        self.pending = ""

    def _emit(self, value: str) -> None:
        if not value:
            return
        if self.in_think:
            if self.on_reasoning:
                self.on_reasoning(value)
        else:
            self.on_text(value)

    def feed(self, value: str) -> None:
        data = self.pending + value
        self.pending = ""
        while data:
            marker = self.CLOSE if self.in_think else self.OPEN
            index = data.find(marker)
            if index >= 0:
                self._emit(data[:index])
                data = data[index + len(marker):]
                self.in_think = not self.in_think
                continue

            keep = 0
            for size in range(1, min(len(marker), len(data) + 1)):
                if data.endswith(marker[:size]):
                    keep = size
            if keep:
                self._emit(data[:-keep])
                self.pending = data[-keep:]
            else:
                self._emit(data)
            break

    def finish(self) -> None:
        if self.pending:
            self._emit(self.pending)
            self.pending = ""


class _ToolCallTagStream:
    """Separates XML-style tool calls from visible streamed assistant text."""

    OPEN = "<tool_call>"
    CLOSE = "</tool_call>"

    def __init__(self, emit_text: Callable[[str], None]) -> None:
        self.emit_text = emit_text
        self.pending = ""
        self.capturing = False
        self.current = ""
        self.blocks: list[str] = []

    def feed(self, value: str) -> None:
        data = self.pending + value
        self.pending = ""
        while data:
            if self.capturing:
                end = data.find(self.CLOSE)
                if end < 0:
                    keep = len(self.CLOSE) - 1
                    if len(data) > keep:
                        self.current += data[:-keep]
                        data = data[-keep:]
                    else:
                        self.current += data
                        data = ""
                    continue
                self.current += data[:end]
                self.blocks.append(self.current)
                self.current = ""
                self.capturing = False
                data = data[end + len(self.CLOSE):]
                continue

            start = data.find(self.OPEN)
            if start >= 0:
                if start:
                    self.emit_text(data[:start])
                self.capturing = True
                data = data[start + len(self.OPEN):]
                continue

            keep = len(self.OPEN) - 1
            if len(data) > keep:
                self.emit_text(data[:-keep])
                self.pending = data[-keep:]
            else:
                self.pending = data
            break

    def finish(self) -> list[str]:
        if self.capturing:
            raise LlamaCppError("Model emitted an incomplete <tool_call> block.")
        if self.pending:
            self.emit_text(self.pending)
            self.pending = ""
        return self.blocks


def _parse_xml_tool_call(block: str, index: int) -> dict[str, Any]:
    import html

    match = re.fullmatch(
        r"\s*<function=([^>]+)>(.*?)</function>\s*",
        block,
        flags=re.DOTALL,
    )
    if not match:
        raise LlamaCppError("Malformed XML-style tool call: missing function block.")
    name, body = match.groups()
    arguments: dict[str, Any] = {}
    for parameter in re.finditer(
        r"<parameter=([^>]+)>(.*?)</parameter>",
        body,
        flags=re.DOTALL,
    ):
        key = parameter.group(1).strip()
        raw = html.unescape(parameter.group(2).strip())
        try:
            arguments[key] = json.loads(raw)
        except json.JSONDecodeError:
            arguments[key] = raw
    return {
        "id": f"xml_tool_call_{index}",
        "type": "function",
        "function": {"name": name.strip(), "arguments": json.dumps(arguments, ensure_ascii=False)},
    }


class LlamaCppAdapter:
    """OpenAI-compatible client for an already-running llama.cpp server."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:9931",
        *,
        model: str | None = None,
        timeout: float = 120.0,
        chat_temperature: float = 0.6,
        memory_max_tokens: int = 2048,
        api_key: str | None = None,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must not be empty.")
        if timeout <= 0 or memory_max_tokens < 1:
            raise ValueError("Timeout and token limits must be positive.")
        self.base_url = base_url.rstrip("/")
        self.model = model.strip() if isinstance(model, str) and model.strip() else None
        self.timeout = timeout
        self.chat_temperature = chat_temperature
        self.memory_max_tokens = memory_max_tokens
        self.api_key = api_key
        self._active_response = None
        self._active_response_lock = threading.Lock()
        self._cancel_requested = threading.Event()

    @property
    def is_generating(self) -> bool:
        """Whether a streaming HTTP response is currently active."""
        with self._active_response_lock:
            return self._active_response is not None

    def cancel_generation(self) -> None:
        """Close the active HTTP stream so llama.cpp can stop generating."""
        self._cancel_requested.set()
        with self._active_response_lock:
            response = self._active_response
        if response is not None:
            try:
                response.close()
            except Exception:
                pass

    def _request(self, payload: dict[str, Any], *, accept: str) -> Request:
        headers = {"Content-Type": "application/json", "Accept": accept}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return Request(
            f"{self.base_url}/v1/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )

    def _handle_http_error(self, exc: Exception) -> LlamaCppError:
        if isinstance(exc, HTTPError):
            detail = exc.read().decode("utf-8", errors="replace")
            return LlamaCppError(f"llama.cpp returned HTTP {exc.code}: {detail[:1000]}")
        return LlamaCppError(f"Could not reach llama.cpp at {self.base_url}: {exc}")

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            with urlopen(self._request(payload, accept="application/json"), timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            raise self._handle_http_error(exc) from exc
        try:
            result = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise LlamaCppError("llama.cpp returned invalid JSON.") from exc
        if not isinstance(result, dict) or result.get("error"):
            raise LlamaCppError(f"Invalid llama.cpp response: {result!r}")
        return result

    def _complete_messages(
        self, messages: list[dict[str, Any]], *, temperature: float, max_tokens: int
    ) -> str:
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list.")
        payload: dict[str, Any] = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if self.model:
            payload["model"] = self.model
        result = self._post(payload)
        choices = result.get("choices")
        if not isinstance(choices, list) or not choices:
            raise LlamaCppError("llama.cpp response did not contain a completion choice.")
        message = choices[0].get("message") or {}
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            finish = choices[0].get("finish_reason", "unknown")
            raise LlamaCppError(f"llama.cpp returned empty assistant content; finish_reason={finish}.")
        return content.strip()

    def complete(self, prompt: str) -> str:
        """Generate JSON used only to maintain compact active summaries."""
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must not be empty.")
        content = self._complete_messages(
            [{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=self.memory_max_tokens,
        )
        content = re.sub(r"<think>.*?</think>", "", content, flags=re.IGNORECASE | re.DOTALL).strip()
        if not content:
            raise LlamaCppError("llama.cpp returned no summary after removing reasoning tags.")
        return content

    def chat_stream(
        self,
        messages: list[dict[str, Any]],
        on_delta: Callable[[str], None],
        *,
        on_reasoning: Callable[[str], None] | None = None,
        tools: list[dict[str, Any]] | None = None,
        tool_handler: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
        tool_handlers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] | None = None,
        on_tool: Callable[[str, dict[str, Any], dict[str, Any]], None] | None = None,
        max_tokens: int | None = None,
        require_complete: bool = False,
        preserve_whitespace: bool = False,
    ) -> str:
        """Stream text and execute OpenAI-compatible tool calls until final text."""
        self._cancel_requested.clear()
        while True:
            payload: dict[str, Any] = {
                "messages": messages,
                "temperature": self.chat_temperature,
                "stream": True,
            }
            if self.model:
                payload["model"] = self.model
            if max_tokens is not None:
                payload["max_tokens"] = max_tokens
            if tools:
                payload["tools"] = tools
                payload["tool_choice"] = "auto"

            chunks: list[str] = []
            native_reasoning_seen = False
            stream_event_count = 0
            stream_finish_reason = "missing"
            saw_done = False
            saw_reasoning = False
            saw_content_delta = False
            native_tool_fragments = 0
            reasoning_stream = _ThinkTagStream(
                lambda text: (chunks.append(text), on_delta(text)),
                lambda text: (
                    on_reasoning(text)
                    if on_reasoning and not native_reasoning_seen
                    else None
                ),
            )
            calls: dict[int, dict[str, Any]] = {}
            xml_tool_stream = _ToolCallTagStream(reasoning_stream.feed) if tools else None
            try:
                with urlopen(self._request(payload, accept="text/event-stream"), timeout=self.timeout) as response:
                    with self._active_response_lock:
                        self._active_response = response
                    for raw_line in response:
                        if self._cancel_requested.is_set():
                            raise GenerationCancelled("Generation interrupted by user.")
                        line = raw_line.decode("utf-8", errors="replace").strip()
                        if not line.startswith("data:"):
                            continue
                        data = line[5:].strip()
                        if data == "[DONE]":
                            saw_done = True
                            break
                        try:
                            event = json.loads(data)
                        except json.JSONDecodeError:
                            continue
                        if event.get("error"):
                            raise LlamaCppError(f"llama.cpp stream error: {event['error']}")
                        choices = event.get("choices") or []
                        if not choices:
                            continue
                        stream_event_count += 1
                        stream_finish_reason = choices[0].get("finish_reason") or stream_finish_reason
                        delta = choices[0].get("delta") or {}
                        # Accept only the explicit reasoning_content channel.
                        # Generic keys are ambiguous and may duplicate normal content.
                        reasoning = delta.get("reasoning_content")
                        if isinstance(reasoning, str) and reasoning:
                            saw_reasoning = True
                            if on_reasoning:
                                native_reasoning_seen = True
                                on_reasoning(reasoning)
                        content = delta.get("content")
                        if isinstance(content, str) and content:
                            saw_content_delta = True
                            if xml_tool_stream is not None:
                                xml_tool_stream.feed(content)
                            else:
                                reasoning_stream.feed(content)
                        for fragment in delta.get("tool_calls") or []:
                            native_tool_fragments += 1
                            index = fragment.get("index", 0)
                            call = calls.setdefault(index, {
                                "id": "", "type": "function",
                                "function": {"name": "", "arguments": ""},
                            })
                            if fragment.get("id"):
                                call["id"] += fragment["id"]
                            if fragment.get("type"):
                                call["type"] = fragment["type"]
                            function = fragment.get("function") or {}
                            if function.get("name"):
                                call["function"]["name"] += function["name"]
                            if function.get("arguments"):
                                call["function"]["arguments"] += function["arguments"]
                    with self._active_response_lock:
                        self._active_response = None
            except GenerationCancelled:
                with self._active_response_lock:
                    self._active_response = None
                self._cancel_requested.clear()
                raise
            except Exception as exc:
                with self._active_response_lock:
                    self._active_response = None
                if self._cancel_requested.is_set():
                    self._cancel_requested.clear()
                    raise GenerationCancelled("Generation interrupted by user.") from exc
                if isinstance(exc, (HTTPError, URLError, TimeoutError, OSError)):
                    raise self._handle_http_error(exc) from exc
                raise

            self._cancel_requested.clear()
            xml_blocks = xml_tool_stream.finish() if xml_tool_stream is not None else []
            reasoning_stream.finish()
            for block in xml_blocks:
                parsed = _parse_xml_tool_call(block, len(calls))
                calls[len(calls)] = parsed

            if calls:
                if (tool_handler is None and not tool_handlers) or not tools:
                    raise LlamaCppError("The model requested a tool but no tool handler is configured.")
                assistant_message: dict[str, Any] = {
                    "role": "assistant",
                    "content": "".join(chunks) or None,
                    "tool_calls": [calls[index] for index in sorted(calls)],
                }
                messages.append(assistant_message)
                for call in assistant_message["tool_calls"]:
                    function = call["function"]
                    tool_name = function.get("name", "")
                    arguments: dict[str, Any] = {}
                    try:
                        parsed_arguments = json.loads(function.get("arguments") or "{}")
                        if not isinstance(parsed_arguments, dict):
                            raise ValueError("Tool arguments must be a JSON object.")
                        arguments = parsed_arguments
                        handler_arguments = arguments
                        if tool_name == "workspace_generate_file":
                            context_items = []
                            remaining = 16000
                            for message in reversed(messages):
                                role = message.get("role")
                                content = message.get("content")
                                if role not in {"user", "assistant"} or not isinstance(content, str) or not content.strip():
                                    continue
                                if message.get("tool_calls"):
                                    continue
                                entry = f"{role.upper()}: {content.strip()}"
                                if len(entry) > remaining:
                                    entry = entry[-remaining:]
                                context_items.append(entry)
                                remaining -= len(entry)
                                if remaining <= 0:
                                    break
                            handler_arguments = {
                                **arguments,
                                "_prime_conversation_context": "\n\n".join(reversed(context_items)),
                            }
                        handler = (tool_handlers or {}).get(tool_name)
                        if handler is None and tool_name == "memory":
                            handler = tool_handler
                        if handler is None:
                            raise ValueError(f"Unsupported tool: {tool_name!r}")
                        result = handler(handler_arguments)
                    except GenerationCancelled:
                        raise
                    except Exception as exc:
                        result = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
                    if on_tool:
                        on_tool(tool_name or "unknown", arguments, result)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call.get("id", ""),
                        "content": json.dumps(result, ensure_ascii=False, default=str),
                    })
                continue

            if require_complete:
                if stream_finish_reason == "length":
                    raise LlamaCppError(
                        "File generation reached the model context limit; the destination was not written."
                    )
                if not saw_done:
                    raise LlamaCppError(
                        "File generation stream ended before the server sent its completion marker; "
                        "the destination was not written."
                    )

            raw_answer = "".join(chunks)
            answer = raw_answer if preserve_whitespace else raw_answer.strip()
            if not answer.strip():
                raise LlamaCppError(
                    "llama.cpp stream ended without assistant content "
                    f"(finish_reason={stream_finish_reason}, events={stream_event_count}, "
                    f"reasoning={saw_reasoning}, content_delta={saw_content_delta}, "
                    f"native_tool_fragments={native_tool_fragments}, done={saw_done})."
                )
            messages.append({"role": "assistant", "content": answer})
            return answer

    def generate_file_content(
        self,
        instructions: str,
        *,
        on_progress: Callable[[int], None] | None = None,
        context: str = "",
    ) -> str:
        """Generate raw file content in a separate streaming request with no tools."""
        if not isinstance(instructions, str) or not instructions.strip():
            raise ValueError("File generation instructions must not be empty.")

        system = (
            "You are PRIME's file-content generator. Produce the complete contents "
            "of the requested file and nothing else. Do not use Markdown fences, "
            "preambles, explanations, or tool calls. Preserve the requested format. "
            "If the task is a website, output the complete requested source file. "
            "Do not claim to create or save files; you only return the file contents."
        )
        context_section = (
            "Recent conversation context (prioritize the user's latest requirements and corrections):\n"
            + context.strip()
            + "\n\n"
            if isinstance(context, str) and context.strip()
            else ""
        )
        user = (
            context_section
            + "Generate the file content from these requirements. Return only the raw "
            "file content, starting with the first character of the file.\n\n"
            + instructions.strip()
        )
        character_count = 0

        def receive(delta: str) -> None:
            nonlocal character_count
            character_count += len(delta)
            if on_progress and character_count // 4096 > (character_count - len(delta)) // 4096:
                on_progress(character_count)

        result = self.chat_stream(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            receive,
            max_tokens=-1,
            require_complete=True,
            preserve_whitespace=True,
        )
        if not result.strip():
            raise LlamaCppError("File generation returned empty content; the destination was not written.")
        return result

    def list_models(self) -> list[dict[str, Any]]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = Request(f"{self.base_url}/v1/models", headers=headers)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            raise LlamaCppError(f"Could not list models from {self.base_url}: {exc}") from exc
        models = payload.get("data", []) if isinstance(payload, dict) else []
        return models if isinstance(models, list) else []
