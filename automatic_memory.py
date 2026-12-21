"""Quiet, deferred capture of useful conversation memories.

Conversation turns are journaled locally during chat. Model-based extraction runs
only at a checkpoint (startup recovery or shutdown), never in the response path.
"""
from __future__ import annotations

import json
import re
import sqlite3
import threading
from datetime import datetime, timezone
from typing import Any, Callable
import uuid

try:
    from .memory import DuplicateWorkMemoryError, MemoryLifecycle, MemoryStore
except ImportError:
    from memory import DuplicateWorkMemoryError, MemoryLifecycle, MemoryStore


_ALLOWED_TYPES = {"preference", "project", "decision", "constraint", "ongoing_plan", "fact"}
_SENSITIVE_TYPES = {
    "health", "medical", "religion", "politics", "political", "ethnicity",
    "race", "sexuality", "sexual_orientation", "criminal_history", "financial",
}
_SECRET_PATTERN = re.compile(
    r"(?i)(password|passwd|api[_ -]?key|access[_ -]?token|refresh[_ -]?token|"
    r"secret|private[_ -]?key)\s*[:=]\s*\S+"
)
_INSTRUCTIONS = """You are PRIME's quiet memory organizer. Extract only genuinely useful,
durable information explicitly stated or confirmed by the USER in this conversation.
Assistant text is context only, not evidence. Prefer stable preferences, project
facts/progress, decisions, constraints and ongoing plans. Ignore casual questions,
one-off requests, temporary details, speculation and anything uncertain.

Never save passwords, API keys, tokens, private keys, account numbers, or sensitive
personal information such as health, religion, political affiliation, race/ethnicity,
sexuality or criminal history. Do not infer sensitive facts.

Only return memories that will materially improve future conversations. Merge new
information with matching existing records; do not duplicate them. Importance is
1-5; return only importance 4 or 5. Use domain 'personal' or 'work', and one of
these types: preference, project, decision, constraint, ongoing_plan, fact.
Each content object must contain a concise 'summary'. Keep summaries factual.

Return ONLY JSON:
{"memories":[{"domain":"personal|work","type":"preference","subject":"short stable topic",
"content":{"summary":"durable fact"},"importance":4}]}
If nothing merits saving, return {"memories":[]}."""


class AutomaticMemory:
    """Persist chat turns cheaply; consolidate them with the existing memory system."""

    def __init__(self, store: MemoryStore, lifecycle: MemoryLifecycle,
                 model_call: Callable[[str], Any]) -> None:
        self.store = store
        self.lifecycle = lifecycle
        self.model_call = model_call
        self.session_id = uuid.uuid4().hex
        self._lock = threading.RLock()
        self._db = sqlite3.connect(store.db_path, timeout=15, check_same_thread=False)
        self._db.execute("PRAGMA busy_timeout = 15000")
        self._db.execute(
            """CREATE TABLE IF NOT EXISTS conversation_journal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_text TEXT NOT NULL,
                assistant_text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        self._db.execute(
            "CREATE INDEX IF NOT EXISTS idx_conversation_journal_session "
            "ON conversation_journal(session_id, id)"
        )
        self._db.commit()

    def record_turn(self, user_text: str, assistant_text: str) -> None:
        """Append a completed turn. This performs no model inference."""
        user_text = str(user_text).strip()
        assistant_text = str(assistant_text).strip()
        if not user_text or not assistant_text:
            return
        with self._lock:
            self._db.execute(
                "INSERT INTO conversation_journal "
                "(session_id, user_text, assistant_text, created_at) VALUES (?, ?, ?, ?)",
                (self.session_id, user_text, assistant_text,
                 datetime.now(timezone.utc).isoformat(timespec="seconds")),
            )
            self._db.commit()

    def pending_count(self) -> int:
        with self._lock:
            return int(self._db.execute(
                "SELECT COUNT(*) FROM conversation_journal"
            ).fetchone()[0])

    @staticmethod
    def _parse_response(result: Any) -> dict[str, Any]:
        if isinstance(result, dict):
            payload = result
        elif isinstance(result, str):
            raw = result.strip()
            if raw.startswith("```"):
                raw = raw.strip("`")
                if raw.lower().startswith("json"):
                    raw = raw[4:].strip()
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Automatic memory returned invalid JSON: {exc}") from exc
        else:
            raise ValueError("Automatic memory response must be a JSON object.")
        if not isinstance(payload, dict) or not isinstance(payload.get("memories"), list):
            raise ValueError("Automatic memory response must contain a memories list.")
        return payload

    @staticmethod
    def _safe_candidate(item: Any) -> dict[str, Any] | None:
        if not isinstance(item, dict):
            return None
        domain = item.get("domain")
        memory_type = item.get("type")
        subject = item.get("subject")
        content = item.get("content")
        importance = item.get("importance", 0)
        if domain not in {"personal", "work"} or memory_type not in _ALLOWED_TYPES:
            return None
        if memory_type.casefold() in _SENSITIVE_TYPES:
            return None
        if not isinstance(subject, str) or not 2 <= len(subject.strip()) <= 100:
            return None
        if not isinstance(content, dict):
            return None
        summary = content.get("summary")
        if not isinstance(summary, str) or not 20 <= len(summary.strip()) <= 600:
            return None
        if type(importance) is not int or importance < 4:
            return None
        serialized = subject + " " + summary
        if _SECRET_PATTERN.search(serialized):
            return None
        return {
            "domain": domain,
            "type": memory_type,
            "subject": subject.strip(),
            "content": {"summary": summary.strip()},
        }

    def consolidate_pending(self, limit: int = 24) -> dict[str, int]:
        """Extract and save one bounded batch; called only outside active chat."""
        if type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError("limit must be between 1 and 50.")
        with self._lock:
            rows = self._db.execute(
                "SELECT id, user_text, assistant_text FROM conversation_journal "
                "ORDER BY id LIMIT ?", (limit,)
            ).fetchall()
        if not rows:
            return {"turns": 0, "saved": 0, "updated": 0}

        turns = [
            {"user": row[1], "assistant": row[2]}
            for row in rows
        ]
        existing = [
            {
                "domain": item["domain"], "type": item["type"],
                "subject": item["subject"], "content": item["content"],
            }
            for item in self.store.retrieve_memory(stage="extended")
        ]
        prompt = (
            _INSTRUCTIONS
            + "\n\nEXISTING MEMORIES (merge rather than duplicate):\n"
            + json.dumps(existing, ensure_ascii=False)
            + "\n\nRECENT CONVERSATION TURNS:\n"
            + json.dumps(turns, ensure_ascii=False)
        )
        payload = self._parse_response(self.model_call(prompt))
        candidates = []
        seen: set[tuple[str, str, str]] = set()
        for raw in payload["memories"][:12]:
            candidate = self._safe_candidate(raw)
            if candidate is None:
                continue
            key = (
                candidate["domain"], candidate["type"],
                " ".join(candidate["subject"].casefold().split()),
            )
            if key not in seen:
                seen.add(key)
                candidates.append(candidate)

        saved = 0
        updated = 0
        changed_domains: set[str] = set()
        for item in candidates:
            matches = self.store.retrieve_memory(
                stage="extended", domain=item["domain"],
                memory_type=item["type"], subject=item["subject"], limit=1,
            )
            if matches:
                current = matches[0]
                if current["content"] == item["content"]:
                    continue
                self.store.update_memory(
                    memory_id=current["id"], content=item["content"],
                    expected_revision=current["revision"],
                    change_summary="Automatically consolidated from conversation.",
                    source="automatic_conversation",
                )
                updated += 1
            else:
                try:
                    self.store.store_memory(
                        domain=item["domain"], memory_type=item["type"],
                        subject=item["subject"], content=item["content"],
                        source="automatic_conversation",
                    )
                    saved += 1
                except DuplicateWorkMemoryError:
                    # A concurrent writer created the same work memory; leave it
                    # untouched rather than risk overwriting a newer revision.
                    continue
            changed_domains.add(item["domain"])

        # Refresh each affected compact summary once, not once per memory item.
        for domain in sorted(changed_domains):
            self.lifecycle.refresh_active_summary(domain)

        with self._lock:
            self._db.executemany(
                "DELETE FROM conversation_journal WHERE id = ?",
                [(row[0],) for row in rows],
            )
            self._db.commit()
        return {"turns": len(rows), "saved": saved, "updated": updated}

    def close(self) -> None:
        with self._lock:
            self._db.close()
