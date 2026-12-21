"""Interactive terminal chat for the standalone PRIME V2 project."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

from memory import MemoryLifecycle, MemoryStore
from skill_runtime import SkillRuntime
from prime import ConversationSession, LlamaCppAdapter, LlamaCppError
from voice import VoicePipeline, VoiceError
from voice_mode import run_voice_mode
from tools import MCPManager, ToolExecutor
from integrations.google_tools import register_google_tools
from workspace_tools import register_workspace_tools
from browser_tools import register_browser_tools


PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DB = PROJECT_DIR / "data" / "prime_memory.db"

SYSTEM_PROMPT = """
You are PRIME, a helpful local personal assistant. Be clear, accurate,
practical, and conversational.

Use available capabilities when they genuinely help. Only use browser_search, browser_open, browser_read, browser_click, browser_tabs, browser_close_tab, or browser_download when the user explicitly asks for web research, current web information, or a download; never browse automatically. Use the dedicated Chrome browser, keep to at most 3 tabs, use news=true for latest-news requests, and stop after a failed search rather than repeatedly retrying. Open and read selected articles before presenting them as news. Downloads require user approval and must stay within the configured workspace. Select skills only when they materially help; load the selected skill once and follow its resource map without repeating successful reads. For requested reverse-engineering of shipped applications, binaries, firmware, packaged apps or recorded runtime evidence, load reverse-engineer-anything and follow its target-routing guide. Do not use REA for ordinary source-repository analysis.
Treat the user's
statements as the source of truth. Do not invent facts or claim an operation
succeeded unless its result confirms it. Ask when an important detail is
ambiguous. Never imply that you changed the llama.cpp server or its model.

""".strip()


def print_memories(store: MemoryStore) -> None:
    records = store.retrieve_memory(stage="extended")
    active = store.retrieve_memory(stage="active")
    print("\n--- ACTIVE MEMORY ---")
    if not active:
        print("(empty)")
    for item in active:
        print(f"[{item['domain']}] {item.get('content', {}).get('summary', '')}")

    print("\n--- EXTENDED MEMORY ---")
    if not records:
        print("(empty)")
    for item in records:
        print(
            f"ID: {item['id']} | {item['domain']} | "
            f"{item['type']} | {item['subject']} | rev {item['revision']}"
        )
        print(f"  {item['content']}")
    print()


def show_help() -> None:
    print(
        "\nCommands:\n"
        "  /help        Show commands\n"
        "  /memory      Inspect active and extended memory\n"
        "  /clear       Clear this conversation (saved memory is unchanged)\n"
        "  /models      Show models reported by the local server\n"
        "  /tools       Show tools available to PRIME\n"
        "  /voice       Enter hands-free voice mode (Ctrl+C to leave)\n"
        "  /quit        Exit PRIME\n"
    )


class LiveTerminal:
    """Append-only terminal output: no screen clears, cursor jumps, or full redraws."""

    RESET = "\033[0m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"

    def __init__(self) -> None:
        self.color = bool(getattr(sys.stdout, "isatty", lambda: False)())
        self.reasoning_open = False
        self.answer_open = False

    def _style(self, value: str, style: str) -> str:
        return f"{style}{value}{self.RESET}" if self.color else value

    def reasoning(self, chunk: str) -> None:
        if not self.reasoning_open:
            if self.answer_open:
                sys.stdout.write("\n")
                self.answer_open = False
            title = "+-- MODEL REASONING (LIVE) --------------------------------"
            sys.stdout.write(self._style(title, self.CYAN) + "\n")
            self.reasoning_open = True
        sys.stdout.write(self._style(chunk, self.DIM))
        sys.stdout.flush()

    def answer(self, chunk: str) -> None:
        if self.reasoning_open:
            footer = "+-- END REASONING -----------------------------------------"
            sys.stdout.write("\n" + self._style(footer, self.CYAN) + "\n\n")
            self.reasoning_open = False
        if not self.answer_open:
            sys.stdout.write(self._style("PRIME", self.GREEN) + " > ")
            self.answer_open = True
        sys.stdout.write(chunk)
        sys.stdout.flush()

    def before_tool(self) -> None:
        if self.reasoning_open:
            footer = "+-- END REASONING -----------------------------------------"
            sys.stdout.write("\n" + self._style(footer, self.CYAN) + "\n")
            self.reasoning_open = False
        if self.answer_open:
            sys.stdout.write("\n")
            self.answer_open = False

    def finish(self) -> None:
        if self.reasoning_open:
            footer = "+-- END REASONING -----------------------------------------"
            sys.stdout.write("\n" + self._style(footer, self.CYAN) + "\n")
            self.reasoning_open = False
        if self.answer_open:
            sys.stdout.write("\n")
            self.answer_open = False
        sys.stdout.flush()


def show_tool_result(
    name: str, arguments: dict[str, Any], result: dict[str, Any]
) -> None:
    """Print an accurate, tool-specific execution result and preserve failures."""
    operation = arguments.get("operation")
    label = f"{name} / {operation}" if operation else name

    if not isinstance(result, dict):
        print(
            f"\n[TOOL {label}] FAILED: invalid result type "
            f"{type(result).__name__}: {result!r}"
        )
        return

    succeeded = result.get("ok") is not False
    if succeeded:
        if name == "memory" and operation == "retrieve":
            count = len(result.get("records", []))
            print(f"\n[TOOL {label}] completed - {count} record(s) returned.")
        elif name == "memory" and operation in {"store", "update"}:
            record = result.get("record") or {}
            record_id = record.get("id", "record")
            revision = record.get("revision", "?")
            print(
                f"\n[TOOL {label}] completed - verified "
                f"{record_id} (revision {revision})."
            )
        elif name == "skill":
            print(
                f"\n[TOOL {label}] completed - "
                f"{result.get('skill_id', 'skill')} -> {result.get('path', '')}"
            )
            if operation == "read" and "entries" in result:
                for item in result["entries"]:
                    suffix = "/" if item.get("type") == "directory" else ""
                    print(f"  {item.get('name', '<unnamed>')}{suffix}")
        else:
            print(f"\n[TOOL {label}] completed")

        if result.get("warning"):
            print(f"  Warning: {result['warning']}")
        return

    error = result.get("error") or result.get("message") or result.get("detail")
    if error is None:
        error = (
            "Tool reported failure but supplied no error details. "
            f"Returned result: {result!r}"
        )
    print(f"\n[TOOL {label}] FAILED: {error}")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")

    base_url = os.environ.get("PRIME_BASE_URL", "http://127.0.0.1:9931")
    db_path = Path(os.environ.get("PRIME_DB_PATH", str(DEFAULT_DB))).expanduser()
    api_key = os.environ.get("PRIME_API_KEY")

    adapter = LlamaCppAdapter(
        base_url=base_url,
        api_key=api_key,
        timeout=180,
        memory_max_tokens=2048,
    )

    print("\nPRIME V2")
    print("=" * 48)
    print(f"Server: {base_url}")
    print(f"Memory: {db_path}")
    print("Checking the existing llama.cpp server...\n")

    try:
        models = adapter.list_models()
    except LlamaCppError as exc:
        print(f"\nCould not connect to llama.cpp: {exc}")
        print("Start your model server separately, then run PRIME V2 again.")
        return 1

    print("Server connection: OK")
    if models:
        print("Available model(s):")
        for model in models:
            if isinstance(model, dict):
                print(f"  - {model.get('id', model.get('name', 'unknown'))}")
    else:
        print("The server did not report any models.")

    store = MemoryStore(db_path)
    lifecycle = MemoryLifecycle(store, adapter.complete)

    skills = SkillRuntime(PROJECT_DIR / 'skills')

    voice_pipeline = None
    voice_mode_active = False

    def approve_tool(name: str, arguments: dict[str, Any]) -> bool:
        print(f"\nPRIME requests approval to run: {name}")
        preview_keys = ("to", "cc", "subject", "summary", "start", "end", "name", "url", "filename", "file_id", "folder_id", "path", "source", "destination", "workspace", "cwd", "command", "shell", "operation", "line_start", "line_end", "timeout")
        preview = {key: arguments[key] for key in preview_keys if key in arguments}
        if preview:
            print(f"Action details: {preview}")
        if "body" in arguments or "content" in arguments:
            print("Content is included in this action (not echoed to the terminal).")
        if voice_mode_active and voice_pipeline is not None:
            print("[VOICE] Approval requested. Say yes or no.")
            try:
                voice_pipeline.speak("PRIME is requesting permission for this action. Say yes to approve, or no to deny.")
                audio = voice_pipeline.listen_once(start_timeout=8.0, max_seconds=4.0)
                answer = voice_pipeline.transcribe(audio).strip().lower() if audio is not None else ""
            except (VoiceError, KeyboardInterrupt):
                print("[VOICE] Approval not received; action denied.")
                return False
            approved = answer in {"yes", "yes please", "approve", "approved"}
            denied = answer in {"no", "nope", "deny", "denied"}
            if approved:
                print("[VOICE] Permission granted.")
                return True
            if denied:
                print("[VOICE] Permission denied.")
            else:
                print(f"[VOICE] Unclear response ({answer!r}); action denied.")
            return False
        return input("Approve this action? [y/N] ").strip().lower() in {"y", "yes"}

    tool_executor = ToolExecutor(approval_callback=approve_tool)
    def file_generation_progress(characters: int) -> None:
        print(f"\r[FILE GENERATION] received {characters:,} characters...", end="", flush=True)

    def generate_file_content(
        instructions: str,
        *,
        context: str = "",
    ) -> str:
        print("[FILE GENERATION] Starting a separate no-tools generation pass...")
        try:
            return adapter.generate_file_content(
                instructions,
                on_progress=file_generation_progress,
                context=context,
            )
        finally:
            print()

    register_workspace_tools(
        tool_executor,
        PROJECT_DIR / "workspace",
        approve_tool,
        generate_content=generate_file_content,
    )
    google_connectors = register_google_tools(tool_executor)
    browser = register_browser_tools(tool_executor, PROJECT_DIR / "workspace")
    mcp_manager = MCPManager()
    mcp_config = PROJECT_DIR / "mcp_servers.json"
    if not mcp_config.is_file():
        print(
            "MCP integrations disabled: mcp_servers.json is missing. "
            "Copy mcp_servers.example.json to mcp_servers.json to enable REA."
        )
    else:
        try:
            mcp_manager.connect_config(mcp_config, tool_executor)
        except Exception as exc:
            print(f"MCP configuration error: {type(exc).__name__}: {exc}")
    if mcp_manager.servers:
        mcp_tool_count = sum(
            1 for item in tool_executor.definitions
            if item["function"]["name"].startswith("mcp__")
        )
        print(f"MCP connections: {len(mcp_manager.servers)} server(s), {mcp_tool_count} tool(s)")
    for server_id, error in mcp_manager.errors.items():
        print(f"MCP server {server_id} unavailable: {error}")

    try:
        session = ConversationSession(
            stream_call=adapter.chat_stream,
            memory=lifecycle,
            system_prompt=SYSTEM_PROMPT,
            skills=skills,
            tool_executor=tool_executor,
        )
        if session.automatic_memory.pending_count():
            print("[MEMORY] Recovering notes from the previous session...")
            try:
                result = session.automatic_memory.consolidate_pending()
                print("[MEMORY] Recovered {} new and {} updated memories.".format(result["saved"], result["updated"]))
                session.active_context = store.retrieve_memory(stage="active")
            except Exception as exc:
                print("[MEMORY] Recovery deferred; notes remain safely queued: {}: {}".format(type(exc).__name__, exc))
        print(f"Memory records: {len(store.retrieve_memory(stage='extended'))}")
        print("\nPRIME is ready. Type /help for commands.\n")

        voice_model = os.environ.get("PRIME_PIPER_MODEL") or str(PROJECT_DIR / "models" / "tts" / "en_US-danny-low.onnx")
        voice = VoicePipeline(piper_model=voice_model)
        voice_pipeline = voice

        def tool_callback(display):
            return lambda name, args, result: (display.before_tool(), show_tool_result(name, args, result))

        while True:
            try:
                user_text = input("YOU > ").strip()
            except EOFError:
                print("\nInput closed.")
                break

            if not user_text:
                continue
            command = user_text.lower()

            if command in {"/quit", "/exit"}:
                break
            if command == "/help":
                show_help()
                continue
            if command == "/memory":
                print_memories(store)
                continue
            if command == "/models":
                try:
                    for model in adapter.list_models():
                        print(f"- {model.get('id', model) if isinstance(model, dict) else model}")
                except LlamaCppError as exc:
                    print(f"Model listing failed: {exc}")
                continue
            if command == "/voice":
                voice_mode_active = True
                try:
                    run_voice_mode(session, adapter, voice, LiveTerminal, tool_callback)
                except VoiceError as exc:
                    print(f"\n[VOICE] {exc}\n")
                finally:
                    voice_mode_active = False
                continue
            if command == "/tools":
                print("\n--- AVAILABLE TOOLS ---")
                for definition in session.tool_executor.definitions:
                    function = definition["function"]
                    approval = " (approval required)" if session.tool_executor.requires_approval(function["name"]) else ""
                    print(f"- {function['name']}: {function.get('description', '')}{approval}")
                print()
                continue
            if command == "/clear":
                session.clear_conversation()
                print("Conversation cleared. Persistent memory is unchanged.")
                continue
            if user_text.startswith("/"):
                print("Unknown command. Type /help.")
                continue

            try:
                display = LiveTerminal()
                session.send_stream(
                    user_text,
                    display.answer,
                    on_tool=lambda name, args, result: (
                        display.before_tool(),
                        show_tool_result(name, args, result),
                    ),
                    on_reasoning=display.reasoning,
                )
                display.finish()
                if session.memory_capture_error:
                    print("[MEMORY] Conversation journal warning: {}".format(session.memory_capture_error))
                print()
            except KeyboardInterrupt:
                adapter.cancel_generation()
                display.finish()
                print("\n[PRIME] Generation interrupted. Ready for your next message.\n")
                continue
            except LlamaCppError as exc:
                display.finish()
                print(f"\nPRIME connection error: {exc}\n")
            except Exception as exc:
                display.finish()
                print(f"\nPRIME error: {type(exc).__name__}: {exc}\n")

    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        if "session" in locals():
            try:
                if session.automatic_memory.pending_count():
                    print("\n[MEMORY] Saving important notes from this session...")
                    result = session.automatic_memory.consolidate_pending()
                    remaining = session.automatic_memory.pending_count()
                    print("[MEMORY] {} new, {} updated; {} turn(s) remain queued.".format(result["saved"], result["updated"], remaining))
            except Exception as exc:
                print("[MEMORY] Notes remain queued for the next startup: {}: {}".format(type(exc).__name__, exc))
            finally:
                session.automatic_memory.close()
        browser.close()
        mcp_manager.close()
        store.close()

    print("PRIME V2 closed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
