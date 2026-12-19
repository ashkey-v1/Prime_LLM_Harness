"""PRIME V2 SQLite memory storage and active-summary lifecycle."""
from __future__ import annotations
import json
import re
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable

DOMAINS = {"personal", "work"}
ACTIVE_ID_PREFIX = "active:"


class MemoryErrorBase(Exception):
    """Base exception for memory operations."""


class DuplicateWorkMemoryError(MemoryErrorBase):
    """A work memory already exists and needs a model-generated merge."""

    def __init__(self, existing: dict[str, Any]):
        self.existing = existing
        super().__init__(
            "A matching work memory already exists. Retrieve it, merge the new "
            "information into it, then call update_memory."
        )


class MemoryConflictError(MemoryErrorBase):
    """The record changed after the caller retrieved it."""


class MemoryNotFoundError(MemoryErrorBase):
    """The requested memory does not exist."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _json_object(value: Any, field: str = "content") -> str:
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be a JSON object.")
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must contain JSON-compatible values.") from exc


def _subject_key(subject: str) -> str:
    return " ".join(subject.casefold().split())


def _decode_record(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "domain": row["domain"],
        "type": row["memory_type"],
        "subject": row["subject"],
        "content": json.loads(row["content_json"]),
        "revision": row["revision"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "source": row["source"],
    }


class MemoryStore:
    """Four-operation memory API backed by one SQLite database."""

    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).expanduser().resolve().parent.mkdir(
                parents=True, exist_ok=True
            )
        self._lock = threading.RLock()
        self._db = sqlite3.connect(
            self.db_path, timeout=15, check_same_thread=False
        )
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("PRAGMA busy_timeout = 15000")
        if self.db_path != ":memory:":
            self._db.execute("PRAGMA journal_mode = WAL")
        self._create_schema()

    def _create_schema(self) -> None:
        table_schema = """
            id TEXT PRIMARY KEY,
            domain TEXT NOT NULL,
            memory_type TEXT NOT NULL,
            subject TEXT NOT NULL,
            subject_key TEXT NOT NULL,
            content_json TEXT NOT NULL,
            revision INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            source TEXT NOT NULL DEFAULT 'conversation',
            UNIQUE(memory_type, subject_key)
        """
        with self._lock:
            self._db.execute(
                f"CREATE TABLE IF NOT EXISTS personal_memory ({table_schema})"
            )
            self._db.execute(
                f"CREATE TABLE IF NOT EXISTS work_memory ({table_schema})"
            )
            self._db.executescript(
                """
                CREATE TABLE IF NOT EXISTS active_memory (
                    domain TEXT PRIMARY KEY CHECK(domain IN ('personal', 'work')),
                    content_json TEXT NOT NULL,
                    revision INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS memory_revisions (
                    memory_id TEXT NOT NULL,
                    revision INTEGER NOT NULL,
                    snapshot_json TEXT NOT NULL,
                    saved_at TEXT NOT NULL,
                    change_summary TEXT NOT NULL,
                    PRIMARY KEY(memory_id, revision)
                );

                CREATE INDEX IF NOT EXISTS idx_personal_subject
                    ON personal_memory(subject_key);
                CREATE INDEX IF NOT EXISTS idx_work_subject
                    ON work_memory(subject_key);
                """
            )
            self._db.commit()

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def __enter__(self) -> "MemoryStore":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def _begin(self) -> None:
        self._db.execute("BEGIN IMMEDIATE")

    def _finish(self, success: bool) -> None:
        if success:
            self._db.commit()
        else:
            self._db.rollback()

    def _get_record(self, memory_id: str) -> dict[str, Any] | None:
        for table in ("personal_memory", "work_memory"):
            row = self._db.execute(
                f"SELECT * FROM {table} WHERE id = ?", (memory_id,)
            ).fetchone()
            if row:
                return _decode_record(row)
        return None

    def _get_active(self, domain: str) -> dict[str, Any] | None:
        row = self._db.execute(
            "SELECT * FROM active_memory WHERE domain = ?", (domain,)
        ).fetchone()
        if not row:
            return None
        return {
            "id": f"{ACTIVE_ID_PREFIX}{domain}",
            "domain": domain,
            "type": "active_summary",
            "subject": domain,
            "content": json.loads(row["content_json"]),
            "revision": row["revision"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "source": "model_summary",
        }

    def _save_previous(
        self,
        memory_id: str,
        revision: int,
        snapshot: dict[str, Any],
        change_summary: str,
    ) -> None:
        self._db.execute(
            """INSERT INTO memory_revisions
               (memory_id, revision, snapshot_json, saved_at, change_summary)
               VALUES (?, ?, ?, ?, ?)""",
            (
                memory_id,
                revision,
                json.dumps(snapshot, ensure_ascii=False, sort_keys=True),
                _now(),
                change_summary,
            ),
        )

    def _update_record_tx(
        self,
        current: dict[str, Any],
        content_json: str,
        expected_revision: int,
        change_summary: str,
        source: str | None,
    ) -> dict[str, Any]:
        if current["revision"] != expected_revision:
            raise MemoryConflictError(
                f"Revision conflict for {current['id']}: expected "
                f"{expected_revision}, found {current['revision']}."
            )
        self._save_previous(
            current["id"], current["revision"], current, change_summary
        )
        updated_at = _now()
        next_revision = current["revision"] + 1
        table = f"{current['domain']}_memory"
        self._db.execute(
            f"""UPDATE {table}
                SET content_json = ?, revision = ?, updated_at = ?, source = ?
                WHERE id = ?""",
            (
                content_json,
                next_revision,
                updated_at,
                source or current["source"],
                current["id"],
            ),
        )
        result = dict(current)
        result.update(
            content=json.loads(content_json),
            revision=next_revision,
            updated_at=updated_at,
            source=source or current["source"],
        )
        return result

    def store_memory(
        self,
        *,
        domain: str,
        memory_type: str,
        subject: str,
        content: dict[str, Any],
        source: str = "conversation",
    ) -> dict[str, Any]:
        """Store a memory; newer personal attributes replace matching values.

        Duplicate work records are returned through DuplicateWorkMemoryError
        so the model can semantically merge them before calling update_memory.
        """
        if domain not in DOMAINS:
            raise ValueError("domain must be 'personal' or 'work'.")
        if not isinstance(memory_type, str) or not memory_type.strip():
            raise ValueError("memory_type must not be empty.")
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError("subject must not be empty.")
        content_json = _json_object(content)
        memory_type = memory_type.strip()
        subject_key = _subject_key(subject)
        table = f"{domain}_memory"

        with self._lock:
            self._begin()
            try:
                row = self._db.execute(
                    f"""SELECT * FROM {table}
                        WHERE memory_type = ? AND subject_key = ?""",
                    (memory_type, subject_key),
                ).fetchone()
                if row:
                    existing = _decode_record(row)
                    if domain == "work":
                        raise DuplicateWorkMemoryError(existing)
                    result = self._update_record_tx(
                        existing,
                        content_json,
                        existing["revision"],
                        "Newer confirmed personal information replaced the previous value.",
                        source,
                    )
                else:
                    memory_id = f"mem_{uuid.uuid4().hex}"
                    now = _now()
                    self._db.execute(
                        f"""INSERT INTO {table}
                            (id, domain, memory_type, subject, subject_key,
                             content_json, revision, created_at, updated_at, source)
                            VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)""",
                        (
                            memory_id, domain, memory_type, subject.strip(),
                            subject_key, content_json, now, now, source,
                        ),
                    )
                    result = self._get_record(memory_id)
                self._finish(True)
                return result
            except Exception:
                self._finish(False)
                raise

    def retrieve_memory(
        self,
        *,
        stage: str = "extended",
        domain: str | None = None,
        query: str | None = None,
        memory_type: str | None = None,
        subject: str | None = None,
        include_history: bool = False,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve compact active summaries or detailed extended records."""
        if stage not in {"active", "extended"}:
            raise ValueError("stage must be 'active' or 'extended'.")
        if domain is not None and domain not in DOMAINS:
            raise ValueError("domain must be 'personal' or 'work'.")
        if limit is not None and limit < 1:
            raise ValueError("limit must be positive.")

        with self._lock:
            if stage == "active":
                domains = [domain] if domain else ["personal", "work"]
                records = [
                    item for d in domains
                    if (item := self._get_active(d)) is not None
                ]
            else:
                clauses: list[str] = []
                params: list[Any] = []
                if domain:
                    clauses.append("domain = ?")
                    params.append(domain)
                if memory_type:
                    clauses.append("memory_type = ?")
                    params.append(memory_type)
                if subject:
                    clauses.append("subject_key = ?")
                    params.append(_subject_key(subject))
                if domain:
                    sql = f"SELECT * FROM {domain}_memory"
                else:
                    sql = (
                        "SELECT * FROM (SELECT * FROM personal_memory "
                        "UNION ALL SELECT * FROM work_memory) AS all_memories"
                    )
                if clauses:
                    sql += " WHERE " + " AND ".join(clauses)
                rows = self._db.execute(sql, params).fetchall()
                records = [_decode_record(row) for row in rows]

            if query:
                terms = [term.casefold() for term in re.findall(r"\w+", query)]
                if terms:
                    def score(item: dict[str, Any]) -> int:
                        searchable = (
                            item["subject"] + " " + item["type"] + " " +
                            json.dumps(item["content"], ensure_ascii=False)
                        ).casefold()
                        return sum(term in searchable for term in terms)

                    records = [item for item in records if score(item) > 0]
                    records.sort(
                        key=lambda item: (score(item), item["updated_at"]),
                        reverse=True,
                    )
            else:
                records.sort(key=lambda item: item["updated_at"], reverse=True)

            if limit is not None:
                records = records[:limit]

            if include_history:
                for item in records:
                    history = self._db.execute(
                        """SELECT revision, snapshot_json, saved_at, change_summary
                           FROM memory_revisions WHERE memory_id = ?
                           ORDER BY revision""",
                        (item["id"],),
                    ).fetchall()
                    item["history"] = [
                        {
                            "revision": row["revision"],
                            "snapshot": json.loads(row["snapshot_json"]),
                            "saved_at": row["saved_at"],
                            "change_summary": row["change_summary"],
                        }
                        for row in history
                    ]
            return records

    def update_memory(
        self,
        *,
        memory_id: str,
        content: dict[str, Any],
        expected_revision: int,
        change_summary: str,
        source: str | None = None,
    ) -> dict[str, Any]:
        """Apply a model-prepared replacement or semantic merge.

        Active summaries use IDs 'active:personal' or 'active:work'.
        """
        content_json = _json_object(content)
        if expected_revision < 0:
            raise ValueError("expected_revision cannot be negative.")
        if not isinstance(change_summary, str) or not change_summary.strip():
            raise ValueError("change_summary must not be empty.")

        with self._lock:
            self._begin()
            try:
                if memory_id.startswith(ACTIVE_ID_PREFIX):
                    domain = memory_id[len(ACTIVE_ID_PREFIX):]
                    if domain not in DOMAINS:
                        raise ValueError("Invalid active-memory ID.")
                    row = self._db.execute(
                        "SELECT * FROM active_memory WHERE domain = ?", (domain,)
                    ).fetchone()
                    if row is None:
                        if expected_revision != 0:
                            raise MemoryConflictError(
                                f"Active {domain} summary does not exist; expected revision 0."
                            )
                        now = _now()
                        self._db.execute(
                            """INSERT INTO active_memory
                               (domain, content_json, revision, created_at, updated_at)
                               VALUES (?, ?, 1, ?, ?)""",
                            (domain, content_json, now, now),
                        )
                        result = self._get_active(domain)
                    else:
                        current = self._get_active(domain)
                        if current["revision"] != expected_revision:
                            raise MemoryConflictError(
                                f"Revision conflict for {memory_id}: expected "
                                f"{expected_revision}, found {current['revision']}."
                            )
                        self._save_previous(
                            memory_id, current["revision"], current, change_summary
                        )
                        now = _now()
                        self._db.execute(
                            """UPDATE active_memory SET content_json = ?,
                               revision = revision + 1, updated_at = ? WHERE domain = ?""",
                            (content_json, now, domain),
                        )
                        result = self._get_active(domain)
                else:
                    current = self._get_record(memory_id)
                    if current is None:
                        raise MemoryNotFoundError(f"Memory not found: {memory_id}")
                    result = self._update_record_tx(
                        current, content_json, expected_revision,
                        change_summary, source,
                    )
                self._finish(True)
                return result
            except Exception:
                self._finish(False)
                raise

    def remove_memory(self, *, memory_id: str) -> bool:
        """Permanently remove a memory and its revision history."""
        with self._lock:
            self._begin()
            try:
                if memory_id.startswith(ACTIVE_ID_PREFIX):
                    domain = memory_id[len(ACTIVE_ID_PREFIX):]
                    if domain not in DOMAINS:
                        raise ValueError("Invalid active-memory ID.")
                    cursor = self._db.execute(
                        "DELETE FROM active_memory WHERE domain = ?", (domain,)
                    )
                    removed = cursor.rowcount > 0
                else:
                    personal_cursor = self._db.execute(
                        'DELETE FROM personal_memory WHERE id = ?', (memory_id,)
                    )
                    work_cursor = self._db.execute(
                        'DELETE FROM work_memory WHERE id = ?', (memory_id,)
                    )
                    removed = personal_cursor.rowcount > 0 or work_cursor.rowcount > 0
                if removed:
                    self._db.execute(
                        "DELETE FROM memory_revisions WHERE memory_id = ?",
                        (memory_id,),
                    )
                self._finish(True)
                return removed
            except Exception:
                self._finish(False)
                raise

class MemoryResponseError(ValueError):
    """The model returned an invalid active-summary response."""


def _parse_json_object(result: Any, *, purpose: str) -> dict[str, Any]:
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
            raise MemoryResponseError(f"{purpose} response was not valid JSON: {exc}") from exc
    else:
        raise MemoryResponseError(f"{purpose} response must be a JSON object.")
    if not isinstance(payload, dict):
        raise MemoryResponseError(f"{purpose} response must be a JSON object.")
    return payload



ACTIVE_SUMMARY_INSTRUCTIONS = """You maintain PRIME's compact always-loaded memory summary.

You receive all current extended records for exactly one domain. Create a
compact, useful summary for future conversations. Preserve stable facts,
preferences, important project decisions, current progress, and constraints.
Prioritize information likely to matter again. Do not invent facts or add
interpretations unsupported by the records. Remove anything absent from the
current records; they are the source of truth.

Return ONLY valid JSON: {"summary":"compact natural-language summary"}.

The caller removes the active summary when no extended records remain."""


def _conversation_text(conversation: str | Iterable[dict[str, Any]]) -> str:
    if isinstance(conversation, str):
        text = conversation.strip()
        if not text:
            raise ValueError("conversation must not be empty.")
        return text

    lines: list[str] = []
    for message in conversation:
        if not isinstance(message, dict):
            continue
        role = str(message.get("role", "unknown")).strip().lower()
        message_content = message.get("content", "")
        if isinstance(message_content, list):
            message_content = " ".join(
                str(part.get("text", "")) if isinstance(part, dict) else str(part)
                for part in message_content
            )
        if message_content is not None and str(message_content).strip():
            lines.append(f"{role}: {str(message_content).strip()}")
    if not lines:
        raise ValueError("conversation contains no readable messages.")
    return "\n".join(lines)


def _memory_index(store: MemoryStore) -> list[dict[str, Any]]:
    index = []
    for record in store.retrieve_memory(stage="extended"):
        content = record["content"]
        summary = content.get("summary") or content.get("value") or content.get("description")
        if summary is None:
            summary = json.dumps(content, ensure_ascii=False, sort_keys=True)
        index.append({
            "id": record["id"],
            "domain": record["domain"],
            "type": record["type"],
            "subject": record["subject"],
            "revision": record["revision"],
            "summary": str(summary),
        })
    return index


def _parse_json_object(result: Any, *, purpose: str) -> dict[str, Any]:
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
            raise MemoryResponseError(f"{purpose} response was not valid JSON: {exc}") from exc
    else:
        raise MemoryResponseError(f"{purpose} response must be a JSON object.")
    if not isinstance(payload, dict):
        raise MemoryResponseError(f"{purpose} response must be a JSON object.")
    return payload


def generate_active_summary(
    domain: str,
    *,
    model_call: ModelCall,
    store: MemoryStore,
) -> dict[str, Any] | None:
    """Regenerate an active summary, or remove it when its domain is empty."""
    if domain not in {"personal", "work"}:
        raise ValueError("domain must be 'personal' or 'work'.")

    records = store.retrieve_memory(stage="extended", domain=domain)
    active_id = f"active:{domain}"
    current = store.retrieve_memory(stage="active", domain=domain)

    if not records:
        if current:
            store.remove_memory(memory_id=active_id)
        return None

    prompt = (
        ACTIVE_SUMMARY_INSTRUCTIONS
        + "\n\nDOMAIN: " + domain
        + "\n\nCURRENT EXTENDED RECORDS:\n"
        + json.dumps(records, ensure_ascii=False, sort_keys=True)
    )

    try:
        response = _parse_json_object(model_call(prompt), purpose="Active summary")
        summary = response.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            raise MemoryResponseError(
                "Active-summary response must contain a non-empty 'summary' string."
            )

        expected_revision = current[0]["revision"] if current else 0
        return store.update_memory(
            memory_id=active_id,
            content={"summary": summary.strip()},
            expected_revision=expected_revision,
            change_summary="Regenerated from current extended memory.",
        )
    except Exception:
        # Never leave a stale summary in always-loaded context after a failed
        # refresh; missing context is safer than deleted/outdated information.
        if current:
            store.remove_memory(memory_id=active_id)
        raise


class MemoryLifecycle:
    """Single write path that keeps active summaries synchronized with memory."""

    def __init__(self, store: MemoryStore, model_call: ModelCall):
        self.store = store
        self.model_call = model_call

    def refresh_active_summary(self, domain: str) -> dict[str, Any] | None:
        return generate_active_summary(domain, model_call=self.model_call, store=self.store)

    def refresh_active_summaries(
        self, domains: Iterable[str] = ("personal", "work")
    ) -> dict[str, dict[str, Any] | None]:
        return {
            domain: self.refresh_active_summary(domain)
            for domain in dict.fromkeys(domains)
        }

    def load_active_context(self) -> list[dict[str, Any]]:
        """Load active context and build missing summaries for existing records."""
        active_domains = {
            item["domain"] for item in self.store.retrieve_memory(stage="active")
        }
        domains_with_records = {
            domain for domain in ("personal", "work")
            if self.store.retrieve_memory(stage="extended", domain=domain)
        }
        missing = domains_with_records.difference(active_domains)
        if missing:
            self.refresh_active_summaries(sorted(missing))
        return self.store.retrieve_memory(stage="active")

    def store_memory(self, **kwargs: Any) -> dict[str, Any]:
        record = self.store.store_memory(**kwargs)
        self.refresh_active_summary(record["domain"])
        return record

    def update_memory(self, **kwargs: Any) -> dict[str, Any]:
        memory_id = kwargs.get("memory_id", "")
        if memory_id.startswith("active:"):
            return self.store.update_memory(**kwargs)

        current = next(
            (
                record for record in self.store.retrieve_memory(stage="extended")
                if record["id"] == memory_id
            ),
            None,
        )
        updated = self.store.update_memory(**kwargs)
        if current is not None:
            self.refresh_active_summary(current["domain"])
        return updated

    def remove_memory(self, *, memory_id: str) -> bool:
        if memory_id.startswith("active:"):
            return self.store.remove_memory(memory_id=memory_id)

        current = next(
            (
                record for record in self.store.retrieve_memory(stage="extended")
                if record["id"] == memory_id
            ),
            None,
        )
        removed = self.store.remove_memory(memory_id=memory_id)
        if removed and current is not None:
            self.refresh_active_summary(current["domain"])
        return removed
