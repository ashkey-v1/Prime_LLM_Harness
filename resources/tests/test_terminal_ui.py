import io
import time
import unittest

from rich.console import Console

from interface.terminal_ui import (
    ProgressNotice,
    render_approval_preview,
    render_errors,
    render_error,
    render_help,
    render_message_prompt,
    render_mode,
    render_prime_prefix,
    render_startup,
    render_status,
    render_tool_notice,
    render_tool_result,
)


class TerminalUITests(unittest.TestCase):
    def make_console(self):
        stream = io.StringIO()
        return Console(file=stream, force_terminal=False, color_system=None, width=100), stream

    def test_startup_renders_identity_and_pending_integrations_truthfully(self):
        console, stream = self.make_console()
        render_startup(
            console,
            model_status="ONLINE",
            endpoint="http://127.0.0.1:9931",
            workspace="prime_workspace",
            permission_mode="supervised",
            memory_available=True,
            voice_available=True,
        )
        output = stream.getvalue()
        self.assertIn("P R I M E", output)
        self.assertIn("Activation pending", output)
        self.assertIn("http://127.0.0.1:9931", output)

    def test_help_lists_core_commands_and_error_detail_mode(self):
        console, stream = self.make_console()
        render_help(console)
        output = stream.getvalue()
        self.assertIn("/help", output)
        self.assertIn("/status", output)
        self.assertIn("/voice", output)
        self.assertIn("/errors full", output)
        self.assertIn("/debug on|off", output)

    def test_status_distinguishes_connected_and_pending_services(self):
        console, stream = self.make_console()
        render_status(
            console,
            model_status="ONLINE",
            endpoint="http://127.0.0.1:9931",
            workspace="prime_workspace",
            permission_mode="supervised",
            memory_status=True,
            voice_status=True,
            integrations={
                "Gmail": {"connected": True},
                "Telegram": {"connected": False, "configured": False},
            },
        )
        output = stream.getvalue()
        self.assertIn("Gmail", output)
        self.assertIn("ONLINE", output)
        self.assertIn("PENDING", output)

    def test_approval_preview_shows_exact_operation_and_arguments(self):
        console, stream = self.make_console()
        render_approval_preview(console, "write_file", {"path": "notes.txt"})
        output = stream.getvalue()
        self.assertIn("APPROVAL REQUIRED", output)
        self.assertIn("write_file", output)
        self.assertIn("notes.txt", output)

    def test_error_panel_preserves_error_message(self):
        console, stream = self.make_console()
        render_error(console, "INFERENCE ERROR", "Connection refused")
        output = stream.getvalue()
        self.assertIn("INFERENCE ERROR", output)
        self.assertIn("Connection refused", output)

    def test_error_list_is_concise_and_traceback_is_opt_in(self):
        console, stream = self.make_console()
        entries = [{
            "timestamp": "2026-12-14",
            "component": "inference",
            "operation": "request_completion",
            "error_type": "ConnectionError",
            "message": "Connection refused",
            "status": "open",
            "traceback": "TRACEBACK DETAIL",
        }]
        render_errors(console, entries)
        output = stream.getvalue()
        self.assertIn("Connection refused", output)
        self.assertNotIn("TRACEBACK DETAIL", output)

        console, stream = self.make_console()
        render_errors(console, entries, include_tracebacks=True)
        self.assertIn("TRACEBACK DETAIL", stream.getvalue())

    def test_tool_result_is_short_and_does_not_dump_payload(self):
        console, stream = self.make_console()
        render_tool_result(
            console,
            "search_memory",
            {"summary": "Found two relevant memories", "raw": "LARGE PRIVATE PAYLOAD"},
        )
        output = stream.getvalue()
        self.assertIn("DONE", output)
        self.assertIn("Found two relevant memories", output)
        self.assertNotIn("LARGE PRIVATE PAYLOAD", output)

    def test_tool_failure_is_visible(self):
        console, stream = self.make_console()
        render_tool_result(console, "write_file", {"error": "Permission denied"})
        output = stream.getvalue()
        self.assertIn("TOOL FAILED", output)
        self.assertIn("Permission denied", output)

    def test_progress_notice_only_emits_after_delay_and_stops_cleanly(self):
        console, stream = self.make_console()
        progress = ProgressNotice(console, "Still waiting", delay=0.02).start()
        time.sleep(0.06)
        progress.stop()
        self.assertIn("Still waiting", stream.getvalue())

    def test_progress_notice_calls_voice_callback_only_after_delay(self):
        console, stream = self.make_console()
        spoken = []
        progress = ProgressNotice(
            console, "I'm editing styles.css.", delay=0.02,
            on_emit=spoken.append,
        ).start()
        time.sleep(0.06)
        progress.stop()
        self.assertEqual(spoken, ["I'm editing styles.css."])

    def test_progress_notice_does_not_emit_if_work_finishes_early(self):
        console, stream = self.make_console()
        progress = ProgressNotice(console, "Should not appear", delay=0.05).start()
        time.sleep(0.005)
        progress.stop()
        time.sleep(0.06)
        self.assertNotIn("Should not appear", stream.getvalue())


    def test_debug_renderers_show_raw_json_reasoning_and_stats(self):
        from interface.terminal_ui import (
            render_debug_block,
            render_generation_stats,
            render_model_reasoning,
        )
        console, stream = self.make_console()
        render_debug_block(console, "RAW MODEL TOOL CALL JSON", {
            "function": {"name": "search_web", "arguments": {"query": "test"}}
        })
        render_model_reasoning(console, "I should inspect the source first.")
        render_generation_stats(console, {
            "prompt_tokens": 120,
            "completion_tokens": 30,
            "elapsed_seconds": 1.5,
            "tokens_per_second": 20.0,
        })
        output = stream.getvalue()
        self.assertIn("RAW MODEL TOOL CALL JSON", output)
        self.assertIn("search_web", output)
        self.assertIn("I should inspect the source first.", output)
        self.assertIn("PROMPT TOKENS", output)
        self.assertIn("20.00", output)

    def test_permission_mode_panel_explains_session_policy(self):
        console, stream = self.make_console()
        render_mode(console, "full")
        output = stream.getvalue()
        self.assertIn("FULL", output)
        self.assertIn("prohibitions remain active", output)
        self.assertIn("session-only", output)

    def test_conversation_prompts_and_tool_notice_render(self):
        console, stream = self.make_console()
        prompt = render_message_prompt(console)
        render_prime_prefix(console)
        render_tool_notice(console, "search_memory")
        output = stream.getvalue()
        self.assertIn("YOU", prompt)
        self.assertIn("PRIME", output)
        self.assertIn("TOOL", output)
        self.assertIn("search_memory", output)


if __name__ == "__main__":
    unittest.main()
