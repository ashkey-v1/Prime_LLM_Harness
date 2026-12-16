"""Small persistent error journal for PRIME. Stores technical diagnostics, not user prompts."""
import json
import threading
import traceback
from datetime import datetime, timezone
from pathlib import Path


class ErrorJournal:
    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def record(self, exc, *, component, operation="", status="unresolved", details=None):
        if isinstance(exc, BaseException):
            error_type = type(exc).__name__
            message = str(exc)
            trace = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        else:
            error_type = "ReportedError"
            message = str(exc)
            trace = ""
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "component": str(component),
            "operation": str(operation),
            "error_type": error_type,
            "message": message,
            "traceback": trace,
            "status": status,
        }
        if details:
            # Callers must pass safe identifiers only; never pass credentials or raw arguments.
            entry["details"] = details
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self._lock, self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
            return entry
        except OSError:
            # Logging must never crash or mask the original application failure.
            return None

    def recent(self, limit=10):
        if not self.path.exists():
            return []
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
            entries = []
            for line in lines[-max(1, min(int(limit), 100)):]:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
            return list(reversed(entries))
        except OSError:
            return []
