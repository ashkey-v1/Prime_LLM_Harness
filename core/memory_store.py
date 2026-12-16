"""Persistent local memory for PRIME, stored in SQLite with FTS5 retrieval."""
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


class MemoryStore:
    """Backward-compatible personal memory store with ranked full-text search."""

    def __init__(self, database_path):
        self.database_path = str(Path(database_path).expanduser())
        parent = os.path.dirname(os.path.abspath(self.database_path))
        os.makedirs(parent, exist_ok=True)
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=NORMAL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id, id)"
            )
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(memories)")}
            if "category" not in columns:
                connection.execute("ALTER TABLE memories ADD COLUMN category TEXT NOT NULL DEFAULT 'general'")
            if "tags" not in columns:
                connection.execute("ALTER TABLE memories ADD COLUMN tags TEXT NOT NULL DEFAULT ''")
            fts_exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='memories_fts'"
            ).fetchone() is not None
            try:
                connection.execute("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts
                    USING fts5(content, category, tags, content='memories', content_rowid='id')
                """)
                connection.execute("""
                    CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
                        INSERT INTO memories_fts(rowid,content,category,tags)
                        VALUES(new.id,new.content,new.category,new.tags);
                    END
                """)
                connection.execute("""
                    CREATE TRIGGER IF NOT EXISTS memories_ad AFTER DELETE ON memories BEGIN
                        INSERT INTO memories_fts(memories_fts,rowid,content,category,tags)
                        VALUES('delete',old.id,old.content,old.category,old.tags);
                    END
                """)
                connection.execute("""
                    CREATE TRIGGER IF NOT EXISTS memories_au AFTER UPDATE ON memories BEGIN
                        INSERT INTO memories_fts(memories_fts,rowid,content,category,tags)
                        VALUES('delete',old.id,old.content,old.category,old.tags);
                        INSERT INTO memories_fts(rowid,content,category,tags)
                        VALUES(new.id,new.content,new.category,new.tags);
                    END
                """)
                if not fts_exists:
                    connection.execute("INSERT INTO memories_fts(memories_fts) VALUES('rebuild')")
                self.fts_available = True
            except sqlite3.OperationalError:
                self.fts_available = False

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout=15000")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def remember(self, content, category="general", tags=None):
        if not isinstance(content, str):
            return {"error": "Memory content must be text."}
        content = content.strip()
        if not content:
            return {"error": "Memory cannot be empty."}
        category = str(category or "general").strip().lower()[:40]
        clean_tags = sorted({
            str(tag).strip().lower()[:40]
            for tag in (tags or []) if str(tag).strip()
        })[:12]
        with self._connect() as connection:
            existing = connection.execute(
                "SELECT id FROM memories WHERE lower(trim(content))=lower(trim(?)) LIMIT 1",
                (content,)
            ).fetchone()
            if existing:
                return {"saved": False, "duplicate": True, "id": existing["id"],
                        "message": "An identical memory already exists."}
            cursor = connection.execute(
                "INSERT INTO memories (content, created_at, category, tags) VALUES (?, ?, ?, ?)",
                (content, datetime.now(timezone.utc).isoformat(), category, ", ".join(clean_tags))
            )
            return {"saved": True, "id": cursor.lastrowid, "content": content,
                    "category": category, "tags": clean_tags}

    def search(self, query, limit=10):
        query = str(query or "").strip()
        terms = re.findall(r"[A-Za-z0-9_]{2,}", query)
        if not terms:
            return {"memories": [], "query": query}
        limit = max(1, min(int(limit), 30))
        with self._connect() as connection:
            rows = []
            if self.fts_available:
                match = " OR ".join('"' + term.replace('"', '""') + '"*' for term in terms[:12])
                try:
                    rows = connection.execute("""
                        SELECT m.id,m.content,m.created_at,m.category,m.tags,
                               bm25(memories_fts) AS score
                        FROM memories_fts f JOIN memories m ON m.id=f.rowid
                        WHERE memories_fts MATCH ? ORDER BY score LIMIT ?
                    """, (match, limit)).fetchall()
                except sqlite3.OperationalError:
                    rows = []
            if not rows:
                where = " OR ".join("content LIKE ?" for _ in terms[:8])
                params = [f"%{term}%" for term in terms[:8]] + [limit]
                rows = connection.execute(
                    f"SELECT id,content,created_at,category,tags,0.0 AS score FROM memories WHERE {where} ORDER BY id DESC LIMIT ?",
                    params
                ).fetchall()
        return {"query": query, "memories": [
            {"id": row["id"], "content": row["content"], "created_at": row["created_at"],
             "category": row["category"], "tags": row["tags"],
             "score": round(float(row["score"]), 5)}
            for row in rows
        ]}

    def create_chat_session(self):
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO chat_sessions (created_at, updated_at) VALUES (?, ?)",
                (now, now)
            )
            return int(cursor.lastrowid)

    def latest_chat_session(self):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT id FROM chat_sessions "
                "WHERE EXISTS (SELECT 1 FROM chat_messages WHERE session_id=chat_sessions.id) "
                "ORDER BY updated_at DESC, id DESC LIMIT 1"
            ).fetchone()
        return int(row["id"]) if row else None

    def load_chat_messages(self, session_id):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT role, content FROM chat_messages WHERE session_id=? ORDER BY id",
                (int(session_id),)
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in rows]

    def save_chat_message(self, session_id, role, content):
        if role not in {"user", "assistant"} or not isinstance(content, str) or not content.strip():
            return None
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            exists = connection.execute(
                "SELECT 1 FROM chat_sessions WHERE id=?", (int(session_id),)
            ).fetchone()
            if not exists:
                return None
            cursor = connection.execute(
                "INSERT INTO chat_messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (int(session_id), role, content, now)
            )
            connection.execute(
                "UPDATE chat_sessions SET updated_at=? WHERE id=?",
                (now, int(session_id))
            )
            return int(cursor.lastrowid)

    def delete_chat_message(self, message_id):
        with self._connect() as connection:
            connection.execute("DELETE FROM chat_messages WHERE id=?", (int(message_id),))


    def recent(self, limit=10):
        limit = max(1, min(int(limit), 30))
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT id,content,created_at,category,tags FROM memories ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return {"memories": [dict(row) for row in rows]}
