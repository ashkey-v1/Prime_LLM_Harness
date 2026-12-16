from pathlib import Path
p = Path("prime_core.py")
s = p.read_text(encoding="utf-8")
start = s.index("MAX_TOOL_ROUNDS_PER_TURN = 8")
end = s.index("\n\ndef is_voice_exit_command", start)
replacement = '''MAX_CONSECUTIVE_STALLED_ROUNDS = 2


def _tool_call_signature(name, arguments):
    """Stable identity for detecting a repeated tool operation within one turn."""
    return name, json.dumps(arguments, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _stop_tool_execution(messages, speaker, reason):
    notice = f"I stopped tool execution safely: {reason}"
    console.print(f"[yellow]{notice}[/yellow]")
    messages.append({"role": "assistant", "content": notice})
    save_chat_message("assistant", notice)
    if speaker:
        speaker.say(notice)


def run_turn(messages, speaker=None):
    """Run useful tool steps until completion or consecutive no-progress rounds."""
    current_names = {"request_capabilities"} | set(progressive_loader.CORE_TOOL_NAMES)
    tools = progressive_loader.initial_tools()
    seen_calls = set()
    stalled_rounds = 0

    while True:
        result = request_completion(messages, speaker=speaker, tools=tools)
        if result is None:
            return False

        calls = result.get("tool_calls") or []
        content = result.get("content", "")
        if not calls:
            if content:
                messages.append({"role": "assistant", "content": content})
                save_chat_message("assistant", content)
                if speaker:
                    speaker.say(content)
            return True

        messages.append({
            "role": "assistant",
            "content": content or None,
            "tool_calls": calls,
        })
        round_made_progress = False

        for call in calls:
            function = call.get("function", {})
            name = function.get("name", "")
            try:
                raw_arguments = function.get("arguments")
                if not isinstance(raw_arguments, str) or not raw_arguments.strip():
                    raise ValueError("Tool arguments were empty or incomplete; nothing was executed.")
                arguments = json.loads(raw_arguments)
                if not isinstance(arguments, dict):
                    raise TypeError("Tool arguments must be a JSON object.")

                signature = _tool_call_signature(name, arguments)
                if signature in seen_calls:
                    tool_result = {
                        "error": "Repeated identical tool call blocked. Reuse the previous result and choose a different next step.",
                        "error_type": "duplicate_call",
                    }
                else:
                    seen_calls.add(signature)
                    if name == "request_capabilities":
                        expanded = progressive_loader.expand(
                            current_names, arguments.get("groups", [])
                        )
                        if expanded.get("error"):
                            tool_result = expanded
                        else:
                            added = expanded.get("tools_added", [])
                            current_names.update(added)
                            tools = (
                                progressive_loader.initial_tools()
                                + registry.available(
                                    current_names
                                    - {"request_capabilities"}
                                    - progressive_loader.CORE_TOOL_NAMES
                                )
                            )
                            tool_result = {
                                "groups_loaded": expanded.get("groups_loaded", []),
                                "tools_added": added,
                            }
                            if added:
                                round_made_progress = True
                            reason = arguments.get("reason")
                            if reason:
                                console.print(f"[dim]Loading capabilities: {reason}[/dim]")
                    else:
                        render_tool_notice(console, name)
                        activity_message = _tool_activity_message(name, arguments)
                        progress = ProgressNotice(
                            console, activity_message,
                            on_emit=speaker.say if speaker is not None else None,
                        ).start()
                        try:
                            tool_result = execute_tool(name, arguments)
                        finally:
                            progress.stop()
                        if not (isinstance(tool_result, dict) and tool_result.get("error")):
                            round_made_progress = True
            except (json.JSONDecodeError, TypeError, ValueError) as exc:
                tool_result = {
                    "error": f"Invalid tool arguments: {exc}",
                    "error_type": "invalid_arguments",
                }
            except Exception as exc:
                error_journal.record(exc, component="orchestration", operation=name)
                tool_result = {
                    "error": f"{type(exc).__name__}: {exc}",
                    "error_type": "orchestration_error",
                }

            render_tool_result(console, name, tool_result)
            if DEBUG_TERMINAL:
                render_debug_block(
                    console, f"TOOL RESULT JSON · {name}", tool_result,
                    style="green" if not (isinstance(tool_result, dict) and tool_result.get("error")) else "red",
                )
            messages.append({
                "role": "tool",
                "tool_call_id": call.get("id", ""),
                "content": json.dumps(tool_result, ensure_ascii=False, default=str),
            })

        if round_made_progress:
            stalled_rounds = 0
        else:
            stalled_rounds += 1

        if stalled_rounds >= MAX_CONSECUTIVE_STALLED_ROUNDS:
            _stop_tool_execution(
                messages, speaker,
                f"{MAX_CONSECUTIVE_STALLED_ROUNDS} consecutive tool rounds made no progress.",
            )
            return True
'''
s = s[:start] + replacement + s[end:]
p.write_text(s, encoding="utf-8")
print("Replaced fixed tool caps with consecutive no-progress protection")
