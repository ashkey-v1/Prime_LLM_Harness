"""Presentation-only Rich terminal UI for PRIME."""
from pathlib import Path
import json
import threading

from rich import box
from rich.panel import Panel
from rich.live import Live
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text


ACCENT = "bright_cyan"
BORDER = "cyan"


class ProgressNotice:
    """Show one truthful activity note only after a period of silence."""

    def __init__(self, console, message, delay=10, on_emit=None):
        self.console = console
        self.message = message
        self.delay = delay
        self.on_emit = on_emit
        self._timer = None
        self._lock = threading.Lock()
        self._active = False

    def _schedule_locked(self):
        if self._timer is not None:
            self._timer.cancel()
        self._timer = threading.Timer(self.delay, self._emit)
        self._timer.daemon = True
        self._timer.start()

    def _emit(self):
        # Serialize the terminal write with stop(); never print after the notice is stopped.
        with self._lock:
            if not self._active:
                return
            self._timer = None
            message = self.message
            self.console.print(f"[dim cyan]> {message}[/dim cyan]")
        if self.on_emit is not None:
            try:
                self.on_emit(message)
            except Exception:
                # Progress speech must never interrupt the task itself.
                pass

    def start(self):
        with self._lock:
            self._active = True
            self._schedule_locked()
        return self

    def pulse(self):
        """Reset the silence timer when real work produces another event."""
        with self._lock:
            if self._active:
                self._schedule_locked()

    def update(self, message):
        with self._lock:
            self.message = message
            if self._active:
                self._schedule_locked()

    def stop(self):
        with self._lock:
            self._active = False
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None


def _state(value):
    """Render a concise, truthful status label."""
    normalized = str(value).strip().upper() if value is not None else "UNKNOWN"
    if value is True or normalized in {"ONLINE", "CONNECTED", "READY", "AVAILABLE"}:
        return "[bold green][+] ONLINE[/bold green]"
    if value is False or normalized in {"OFFLINE", "DISCONNECTED", "UNAVAILABLE", "ERROR"}:
        return "[bold red][x] OFFLINE[/bold red]"
    if normalized in {"PENDING", "NOT CONFIGURED", "NOT CONNECTED"}:
        return "[yellow][-] PENDING[/yellow]"
    if normalized == "CONFIGURED":
        return "[bold yellow][~] CONFIGURED[/bold yellow]"
    return f"[yellow][-] {normalized}[/yellow]"


def _section(title):
    return Text(title.upper(), style="bold bright_cyan")


def render_startup(console, *, model_status, endpoint, workspace, permission_mode,
                   memory_available=True, voice_available=True):
    """Render a slim startup strip with only the essentials."""
    overview = Table.grid(expand=True, padding=(0, 1))
    overview.add_column(ratio=1)
    overview.add_column(ratio=1)
    overview.add_row(
        f"[dim]MODEL[/dim] {_state(model_status)}",
        f"[dim]POLICY[/dim] [bold yellow]{permission_mode.upper()}[/bold yellow]",
    )
    overview.add_row(
        f"[dim]MEMORY[/dim] {_state(memory_available)}",
        f"[dim]VOICE[/dim] {_state(voice_available)}",
    )
    services = (
        "[bold]Google[/bold] [yellow]on-demand[/yellow]  "
        "[bold]Telegram[/bold] [yellow]Activation pending[/yellow]  "
    )
    body = Table.grid(expand=True, padding=(0, 0))
    body.add_column()
    body.add_row(overview)
    body.add_row(f"[dim]INTEGRATIONS[/dim]  {services}")
    body.add_row(
        f"[dim]API[/dim] {endpoint}  "
        f"[dim]WORKSPACE[/dim] {Path(workspace).name}"
    )
    body.add_row(
        "[bold bright_cyan]/help[/bold bright_cyan] help  "
        "[bold bright_cyan]/status[/bold bright_cyan] status  "
        "[bold bright_cyan]/voice[/bold bright_cyan] voice  "
        "[bold bright_cyan]/exit[/bold bright_cyan] quit"
    )
    console.print()
    console.print(Panel(
        body,
        title="[bold bright_cyan]P R I M E[/bold bright_cyan] [dim]· LOCAL INTELLIGENCE[/dim]",
        border_style=ACCENT,
        box=box.ROUNDED,
        padding=(0, 1),
    ))
    console.print("[dim]Ready when you are.[/dim]")


def render_help(console):
    table = Table(
        box=box.SIMPLE_HEAVY,
        show_header=True,
        header_style="bold bright_cyan",
        expand=True,
        padding=(0, 1),
    )
    table.add_column("COMMAND", style="bold", no_wrap=True)
    table.add_column("DESCRIPTION")
    rows = [
        ("/help", "Show available commands"),
        ("/status", "Runtime and integration diagnostics"),
        ("/debug on|off", "Show or hide raw model/tool diagnostics"),
        ("/errors", "Show recent errors (summary)"),
        ("/errors full", "Show recent errors with tracebacks"),
        ("/mode", "Show current permission mode"),
        ("/mode restricted|supervised|full", "Change permission mode (Full requires confirmation)"),
        ("/clear", "Start a new conversation; previous chat remains saved"),
        ("/voice", "Enter voice conversation mode"),
        ("/exit", "Exit PRIME"),
    ]
    for command, description in rows:
        table.add_row(command, description)
    console.print(Panel(
        table,
        title="[bold bright_cyan]PRIME  /  COMMANDS[/bold bright_cyan]",
        border_style=BORDER,
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def render_status(console, *, model_status, endpoint, workspace, permission_mode,
                  memory_status, voice_status, integrations):
    table = Table(
        box=box.SIMPLE_HEAVY,
        expand=True,
        header_style="bold bright_cyan",
        padding=(0, 1),
    )
    table.add_column("COMPONENT", style="bold", no_wrap=True)
    table.add_column("STATUS", no_wrap=True)
    table.add_column("DETAILS", overflow="fold")
    table.add_row("Model server", _state(model_status), endpoint)
    table.add_row("Memory", _state(memory_status), "Conversation and RAG store")
    table.add_row("Voice", _state(voice_status), "Available on demand")
    table.add_row(
        "Permissions",
        f"[bold yellow]{permission_mode.upper()}[/bold yellow]",
        "Current session policy",
    )
    for name, result in integrations.items():
        if isinstance(result, dict):
            connected = result.get("connected")
            configured = result.get("configured")
            if connected:
                state = "CONNECTED"
            elif configured:
                state = "CONFIGURED"
            else:
                state = "NOT CONFIGURED"
            detail = (
                result.get("message")
                or result.get("error")
                or result.get("credential_storage")
                or ""
            )
        else:
            state, detail = "UNKNOWN", str(result)
        table.add_row(name, _state(state), str(detail)[:180])

    console.print(Panel(
        table,
        title="[bold bright_cyan]PRIME  /  SYSTEM STATUS[/bold bright_cyan]",
        subtitle=f"[dim]Workspace: {workspace}[/dim]",
        border_style=BORDER,
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def render_mode(console, mode):
    descriptions = {
        "restricted": "Read-only access. Mutations and external actions are blocked.",
        "supervised": "Normal operation. Sensitive or mutating actions require approval.",
        "full": (
            "Workspace mutations may proceed without per-action approval for this session. "
            "Permanent prohibitions remain active."
        ),
    }
    normalized = str(mode).lower()
    detail = descriptions.get(normalized, "Unknown permission policy.")
    console.print(Panel(
        f"[bold yellow]{normalized.upper()}[/bold yellow]\n\n{detail}\n\n"
        "[dim]Full Access is session-only and resets when PRIME restarts.[/dim]",
        title="[bold bright_cyan]PRIME  /  PERMISSION MODE[/bold bright_cyan]",
        border_style="yellow" if normalized == "full" else BORDER,
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def render_errors(console, entries, *, include_tracebacks=False):
    """Render concise error diagnostics, optionally including stored tracebacks."""
    if not entries:
        console.print("[bold green]No recorded errors.[/bold green]")
        return

    table = Table(
        box=box.SIMPLE_HEAVY,
        expand=True,
        header_style="bold bright_cyan",
        padding=(0, 1),
    )
    table.add_column("TIME", no_wrap=True)
    table.add_column("COMPONENT", no_wrap=True)
    table.add_column("OPERATION", overflow="fold")
    table.add_column("ERROR", overflow="fold")
    table.add_column("STATUS", no_wrap=True)
    for entry in entries:
        table.add_row(
            str(entry.get("timestamp", "")),
            str(entry.get("component", "")),
            str(entry.get("operation", "")),
            f"{entry.get('error_type', 'Error')}: {entry.get('message', '')}",
            str(entry.get("status", "")),
        )

    console.print(Panel(
        table,
        title="[bold red]PRIME  /  RECENT ERRORS[/bold red]",
        subtitle="[dim]Most recent recorded entries[/dim]",
        border_style="red",
        box=box.ROUNDED,
        padding=(1, 2),
    ))

    if include_tracebacks:
        for entry in entries:
            trace = entry.get("traceback", "")
            if trace:
                console.print(Panel(
                    str(trace)[-3000:],
                    title=f"[bold red]{entry.get('component', 'Error')} · {entry.get('operation', '')}[/bold red]",
                    border_style="red",
                    box=box.ROUNDED,
                    padding=(1, 2),
                ))


def render_message_prompt(console):
    """Print the consistent user prompt; input remains owned by the caller."""
    console.print()
    return "[bold bright_cyan]YOU[/bold bright_cyan] [dim]>[/dim] "


def render_prime_prefix(console):
    """Print PRIME's consistent response prefix."""
    console.print("[bold green]PRIME[/bold green] [dim]>[/dim] ", end="")


def render_activity(console, message):
    """Display a truthful, non-interactive activity note."""
    console.print(f"[dim cyan]> {message}[/dim cyan]")


def render_tool_notice(console, tool_name):
    """Show a concise capability execution label."""
    console.print(f"[dim cyan]TOOL[/dim cyan] [bold]{tool_name}[/bold]")


def render_tool_result(console, tool_name, result):
    """Show a short outcome, never dumping full tool payloads into the terminal."""
    if isinstance(result, dict) and result.get("error"):
        detail = str(result.get("error"))[:220]
        console.print(Panel(
            detail,
            title=f"[bold red]TOOL FAILED[/bold red] · {tool_name}",
            border_style="red",
            box=box.ROUNDED,
            padding=(0, 2),
        ))
        return
    summary = ""
    if isinstance(result, dict):
        summary = result.get("summary") or result.get("message") or ""
    suffix = f" — {str(summary)[:160]}" if summary else " — result returned to PRIME"
    console.print(f"[dim green]DONE[/dim green] [bold]{tool_name}[/bold][dim]{suffix}[/dim]")



def render_debug_block(console, title, payload, *, style="cyan", language="json"):
    """Render an unabridged local diagnostic payload in the terminal."""
    if isinstance(payload, str):
        source = payload
    else:
        source = json.dumps(payload, ensure_ascii=False, indent=2, default=str)
    console.print(Panel(
        Syntax(source, language, theme="ansi_dark", word_wrap=True),
        title=f"[bold {style}]{title}[/bold {style}]",
        border_style=style,
        box=box.ROUNDED,
        padding=(1, 2),
    ))



class ModelReasoningLive:
    """Render model reasoning progressively with throttled Rich Live refreshes."""
    def __init__(self, console, refresh_per_second=5):
        self.console = console
        self.parts = []
        self._live = None
        self._started = False
        self._stopped = False
        self._refresh_per_second = refresh_per_second

    def start(self):
        if self._started or self._stopped:
            return
        self._live = Live(
            render_model_reasoning_panel("Waiting for model reasoning stream..."),
            console=self.console,
            refresh_per_second=self._refresh_per_second,
            transient=False,
            vertical_overflow="visible",
        )
        self._live.start()
        self._started = True

    def update(self, chunk):
        if not chunk or self._stopped:
            return
        self.parts.append(str(chunk))
        if not self._started:
            self.start()
        self._live.update(render_model_reasoning_panel("".join(self.parts)), refresh=False)

    def stop(self):
        if self._stopped:
            return
        self._stopped = True
        if self._live is not None and self._started:
            if not self.parts:
                self._live.update(
                    render_model_reasoning_panel(
                        "No separate reasoning stream was provided by the model for this response."
                    ),
                    refresh=True,
                )
            self._live.stop()
            self._live = None


def render_model_reasoning_panel(text):
    """Build the distinct thinking panel used by the live renderer."""
    return Panel(
        Text(str(text), style="magenta", overflow="fold"),
        title="[bold magenta]THINKING[/bold magenta] [dim](live)[/dim]",
        border_style="magenta",
        box=box.ROUNDED,
        padding=(1, 2),
    )


def render_model_reasoning(console, text):
    """Render a completed reasoning section when a live renderer is not used."""
    if text:
        console.print(render_model_reasoning_panel(text))


def render_generation_stats(console, stats):
    """Display only generation metrics actually reported or measured."""
    if not stats:
        return
    items = []
    for key, label in (
        ("prompt_tokens", "PROMPT TOKENS"),
        ("completion_tokens", "GENERATED TOKENS"),
        ("total_tokens", "TOTAL TOKENS"),
        ("elapsed_seconds", "ELAPSED"),
        ("tokens_per_second", "TOKENS/SEC"),
        ("time_to_first_token", "FIRST TOKEN"),
    ):
        value = stats.get(key)
        if value is not None:
            if isinstance(value, float):
                value = f"{value:.2f}s" if "seconds" in key or "token" in key and key == "time_to_first_token" else f"{value:.2f}"
            items.append(f"[dim]{label}[/dim] [bold]{value}[/bold]")
    if items:
        console.print("[dim]GENERATION[/dim]  " + "  |  ".join(items))

def render_approval_preview(console, tool_name, preview):
    """Display the exact operation preview; approval input remains in the caller."""
    rendered = Syntax(
        json.dumps(preview, ensure_ascii=False, indent=2, default=str),
        "json",
        theme="ansi_dark",
        word_wrap=True,
    )
    console.print(Panel(
        rendered,
        title=f"[bold yellow]APPROVAL REQUIRED[/bold yellow] · {tool_name}",
        subtitle="[dim]Review the operation before allowing PRIME to continue.[/dim]",
        border_style="yellow",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def render_error(console, title, message):
    """Render a concise error without hiding the underlying message."""
    console.print(Panel(
        str(message),
        title=f"[bold red]{title}[/bold red]",
        border_style="red",
        box=box.ROUNDED,
        padding=(0, 2),
    ))
