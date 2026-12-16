"""Central permission policy with exact, one-use approvals and audit logging."""
import hashlib
import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path


class PermissionManager:
    PROHIBITED = {
        "change_system_settings", "modify_system_settings",
        "delete_system_file", "delete_system_files",
    }
    AUTOMATIC = {
        "remember", "search_memory", "search_knowledge", "list_directory", "read_file",
        "discover_skills", "load_skill", "read_skill_reference",
        "propose_skill_improvement", "search_files", "get_file_info",
        "find_duplicates", "compare_files", "web_search", "news_search",
        "image_search", "search_suggestions", "open_url",
        "extract_page_content", "follow_link", "research_report",
        "read_project_file", "inspect_project", "search_code", "read_symbol",
        "analyze_code", "propose_patch", "run_linter", "git_status",
        "git_diff", "git_log", "read_pdf", "read_docx", "read_xlsx",
        "extract_document_data", "summarize_document", "analyze_csv",
        "system_info", "disk_usage", "list_processes", "inspect_process",
        "list_windows", "service_status", "network_status", "gpu_status",
        # Gmail read operations and draft creation are trusted after OAuth authorization.
        "gmail_status", "gmail_search", "gmail_read", "gmail_create_draft",
        "calendar_status", "calendar_list_events", "drive_status", "drive_search", "drive_read",
        "telegram_status", "telegram_get_updates",
    }
    FULL_ACCESS_TOOLS = {
        "create_file", "create_directory", "edit_file", "move_file",
        "drive_create_file", "drive_update_file", "drive_trash_file",
        "copy_file", "delete_file", "apply_patch", "edit_document",
        "replace_in_file", "append_file", "create_document",
    }

    def __init__(self, audit_path, approval_ttl_seconds=300):
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        self.approval_ttl_seconds = approval_ttl_seconds
        self.mode = "supervised"
        self._approvals = {}
        self._lock = threading.Lock()

    def set_mode(self, mode):
        if mode not in {"restricted", "supervised", "full"}:
            raise ValueError("Mode must be restricted, supervised, or full.")
        self.mode = mode
        self._audit({"tool": "permission_mode", "decision": "mode_changed",
                     "mode": mode})
        return self.mode

    @staticmethod
    def _fingerprint(tool_name, arguments):
        canonical = json.dumps(
            {"tool": tool_name, "arguments": arguments},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def _audit(self, event):
        safe_event = dict(event)
        args = safe_event.pop("arguments", {})
        safe_event["argument_keys"] = sorted(args) if isinstance(args, dict) else []
        record = dict(safe_event, timestamp=datetime.now(timezone.utc).isoformat())
        with self.audit_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    def approve_once(self, tool_name, arguments, *, confirmed_by_user=False):
        if not confirmed_by_user:
            raise PermissionError("An explicit user confirmation is required.")
        if tool_name in self.PROHIBITED:
            raise PermissionError("This operation is permanently prohibited.")
        fingerprint = self._fingerprint(tool_name, arguments)
        expires = time.monotonic() + self.approval_ttl_seconds
        with self._lock:
            self._approvals[fingerprint] = expires
        self._audit({"tool": tool_name, "decision": "approved_once"})
        return {"approved": True, "scope": "one exact operation",
                "expires_in_seconds": self.approval_ttl_seconds}

    def evaluate(self, tool_name, arguments):
        if tool_name in self.PROHIBITED:
            decision, reason = "deny", "This operation is permanently excluded by PRIME policy."
        elif self.mode == "restricted" and tool_name == "gmail_create_draft":
            decision, reason = "deny", "Restricted mode blocks creating external drafts."
        elif self.mode == "restricted" and tool_name not in self.AUTOMATIC:
            decision, reason = "deny", "Restricted mode is read-only; switch to Supervised to request approval."
        elif self.mode == "full" and tool_name in self.FULL_ACCESS_TOOLS:
            decision, reason = "allow", "Session Full Access: permitted workspace mutation; path and safety guards still apply."
        elif tool_name in self.AUTOMATIC:
            decision, reason = "allow", "Operation is within the automatic safe-operation policy."
        else:
            fingerprint = self._fingerprint(tool_name, arguments)
            with self._lock:
                expiry = self._approvals.pop(fingerprint, None)
            if expiry is not None and expiry >= time.monotonic():
                decision, reason = "allow", "Exact one-time user approval consumed."
            else:
                decision, reason = "approval_required", "This exact operation requires explicit user approval."
        self._audit({"tool": tool_name, "decision": decision, "reason": reason,
                     "arguments": arguments})
        return {"decision": decision, "reason": reason}
