from pathlib import Path
import re

path = Path("prime_core.py")
source = path.read_text(encoding="utf-8")

old_import = "from rich.panel import Panel\n"
if "from terminal_ui import render_startup" not in source:
    assert source.count(old_import) == 1
    source = source.replace(old_import, old_import + "from terminal_ui import render_startup, render_help, render_status\n", 1)

pattern = r'        console\.print\(Panel\(.*?\n        \)\)\n\n        latest_session = memory\.latest_chat_session\(\)'
replacement = '''        render_startup(
            console,
            model_status=status,
            endpoint=LLAMA_SERVER_URL,
            workspace=WORKSPACE_DIR,
            permission_mode=permission_manager.mode,
            memory_available=memory is not None,
            voice_available=VoiceInput is not None and SpeechSpeaker is not None,
        )

        latest_session = memory.latest_chat_session()'''
source, count = re.subn(pattern, lambda _: replacement, source, count=1, flags=re.S)
assert count == 1, "Could not locate startup dashboard block safely"

old_command = '''            if command in {"/context", "/ctx"}:
                show_context(messages, tools=list(ACTIVE_TOOLS))
                continue
            if command == "/errors":
'''
new_command = '''            if command in {"/help", "/?"}:
                render_help(console)
                continue
            if command == "/status":
                try:
                    with urllib.request.urlopen(f"{LLAMA_SERVER_URL}/health", timeout=3) as response:
                        live_model_status = "ONLINE" if response.status == 200 else "OFFLINE"
                except Exception:
                    live_model_status = "OFFLINE"

                integration_status = {}
                for label, connector in (
                    ("Gmail", gmail),
                    ("Google Calendar", calendar),
                    ("Google Drive", drive),
                    ("Telegram", telegram),
                    ("WhatsApp", whatsapp),
                ):
                    try:
                        integration_status[label] = connector.status()
                    except Exception as exc:
                        integration_status[label] = {
                            "connected": False,
                            "message": f"{type(exc).__name__}: {exc}",
                        }

                render_status(
                    console,
                    model_status=live_model_status,
                    endpoint=LLAMA_SERVER_URL,
                    workspace=WORKSPACE_DIR,
                    permission_mode=permission_manager.mode,
                    memory_status=memory is not None,
                    voice_status=VoiceInput is not None and SpeechSpeaker is not None,
                    integrations=integration_status,
                )
                continue
            if command in {"/context", "/ctx"}:
                show_context(messages, tools=list(ACTIVE_TOOLS))
                continue
            if command == "/errors":
'''
assert source.count(old_command) == 1, "Command insertion point did not match exactly"
source = source.replace(old_command, new_command, 1)

path.write_text(source, encoding="utf-8")
print("Updated prime_core.py with terminal UI, /help, and /status.")
