"""Local SQLite/FTS5 knowledge retrieval for PRIME.

Only indexes explicitly selected folders inside PRIME_WORKSPACE. No cloud APIs,
embeddings downloads, or external services are used.
"""
import hashlib
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from core.sensitive_paths import is_sensitive_path

TEXT_EXTENSIONS = {
    ".txt", ".md", ".csv", ".json", ".py", ".js", ".ts", ".tsx", ".jsx",
    ".html", ".css", ".scss", ".yaml", ".yml", ".toml", ".log", ".xml",
    ".sql", ".ini", ".cfg", ".bat", ".ps1", ".sh"
}
EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", "skills",
    "models", "backups", "dist", "build"
}


class KnowledgeBase:
    """Incremental, workspace-confined document chunk index backed by SQLite FTS5."""

    MAX_FILES = 250
    MAX_FILE_BYTES = 2 * 1024 * 1024
    MAX_TOTAL_BYTES = 80 * 1024 * 1024
    CHUNK_SIZE = 1400
    CHUNK_OVERLAP = 180

    def __init__(self, database_path, workspace_root):
        self.database_path = str(Path(database_path).expanduser())
        self.workspace_root = Path(workspace_root).expanduser().resolve()
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    path TEXT NOT NULL UNIQUE,
                    size_bytes INTEGER NOT NULL,
                    modified_ns INTEGER NOT NULL,
                    content_hash TEXT NOT NULL,
                    indexed_at TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL REFERENCES knowledge_documents(id)
                        ON DELETE CASCADE,
                    path TEXT NOT NULL,
                    chunk_no INTEGER NOT NULL,
                    content TEXT NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_doc ON knowledge_chunks(document_id)")
            fts_exists = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='knowledge_fts'"
            ).fetchone() is not None
            try:
                db.execute("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts
                    USING fts5(path, content, content='knowledge_chunks', content_rowid='id')
                """)
                db.execute("""
                    CREATE TRIGGER IF NOT EXISTS knowledge_chunks_ai AFTER INSERT ON knowledge_chunks BEGIN
                        INSERT INTO knowledge_fts(rowid, path, content)
                        VALUES (new.id, new.path, new.content);
                    END
                """)
                db.execute("""
                    CREATE TRIGGER IF NOT EXISTS knowledge_chunks_ad AFTER DELETE ON knowledge_chunks BEGIN
                        INSERT INTO knowledge_fts(knowledge_fts, rowid, path, content)
                        VALUES ('delete', old.id, old.path, old.content);
                    END
                """)
                db.execute("""
                    CREATE TRIGGER IF NOT EXISTS knowledge_chunks_au AFTER UPDATE ON knowledge_chunks BEGIN
                        INSERT INTO knowledge_fts(knowledge_fts, rowid, path, content)
                        VALUES ('delete', old.id, old.path, old.content);
                        INSERT INTO knowledge_fts(rowid, path, content)
                        VALUES (new.id, new.path, new.content);
                    END
                """)
                if not fts_exists:
                    db.execute("INSERT INTO knowledge_fts(knowledge_fts) VALUES ('rebuild')")
                self.fts_available = True
            except sqlite3.OperationalError:
                self.fts_available = False
            sensitive_rows = db.execute("SELECT id, path FROM knowledge_documents").fetchall()
            for row in sensitive_rows:
                if is_sensitive_path(Path(row["path"])):
                    db.execute("DELETE FROM knowledge_chunks WHERE document_id=?", (row["id"],))
                    db.execute("DELETE FROM knowledge_documents WHERE id=?", (row["id"],))

    def _connect(self):
        db = sqlite3.connect(self.database_path, timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout=15000")
        db.execute("PRAGMA foreign_keys=ON")
        return _Connection(db)

    def _resolve_root(self, path):
        candidate = Path(path).expanduser()
        if not candidate.is_absolute():
            candidate = self.workspace_root / candidate
        candidate = Path(os.path.abspath(candidate))
        try:
            relative = candidate.relative_to(self.workspace_root)
        except ValueError as exc:
            raise PermissionError("Knowledge indexing is restricted to PRIME_WORKSPACE.") from exc
        probe = self.workspace_root
        for part in relative.parts:
            probe = probe / part
            if probe.is_symlink():
                raise PermissionError("Symbolic links are not allowed in indexed paths.")
        if is_sensitive_path(relative):
            raise PermissionError("Credential and session directories cannot be indexed.")
        root = probe.resolve(strict=True)
        if root != self.workspace_root and self.workspace_root not in root.parents:
            raise PermissionError("Knowledge indexing is restricted to PRIME_WORKSPACE.")
        if not root.is_dir():
            raise ValueError("Index target must be a regular directory inside PRIME_WORKSPACE.")
        return root

    @staticmethod
    def _extract(path):
        suffix = path.suffix.lower()
        if suffix in TEXT_EXTENSIONS:
            return path.read_text(encoding="utf-8", errors="replace")
        if suffix == ".pdf":
            try:
                from pypdf import PdfReader
            except ImportError:
                return ""
            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        if suffix == ".docx":
            try:
                from docx import Document
            except ImportError:
                return ""
            doc = Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
        return ""

    @classmethod
    def _chunks(cls, text):
        text = re.sub(r"\x00", "", text or "")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        chunks = []
        start = 0
        while start < len(text):
            end = min(len(text), start + cls.CHUNK_SIZE)
            if end < len(text):
                boundary = text.rfind("\n", start + cls.CHUNK_SIZE // 2, end)
                if boundary > start:
                    end = boundary
            part = text[start:end].strip()
            if part:
                chunks.append(part)
            if end >= len(text):
                break
            start = max(start + 1, end - cls.CHUNK_OVERLAP)
        return chunks

    def index_directory(self, path):
        root = self._resolve_root(path)
        candidates = []
        total_bytes = 0
        truncated = False
        for current, dirs, names in os.walk(root, followlinks=False):
            dirs[:] = [
                name for name in dirs
                if name not in EXCLUDED_DIRS and not name.startswith(".")
                and not is_sensitive_path(name)
                and not (Path(current) / name).is_symlink()
            ]
            for name in names:
                item = Path(current) / name
                if is_sensitive_path(item.relative_to(self.workspace_root)):
                    continue
                if item.suffix.lower() not in TEXT_EXTENSIONS | {".pdf", ".docx"}:
                    continue
                if item.is_symlink() or not item.is_file():
                    continue
                try:
                    stat = item.stat()
                except OSError:
                    continue
                if stat.st_size > self.MAX_FILE_BYTES:
                    continue
                if total_bytes + stat.st_size > self.MAX_TOTAL_BYTES:
                    break
                candidates.append((item, stat))
                total_bytes += stat.st_size
                if len(candidates) >= self.MAX_FILES:
                    truncated = True
                    break
            if len(candidates) >= self.MAX_FILES or total_bytes >= self.MAX_TOTAL_BYTES:
                truncated = True
                break

        indexed = skipped = chunks_added = 0
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            present = set()
            for item, stat in candidates:
                rel = item.relative_to(self.workspace_root).as_posix()
                present.add(rel)
                existing = db.execute(
                    "SELECT id, size_bytes, modified_ns FROM knowledge_documents WHERE path=?",
                    (rel,)
                ).fetchone()
                if existing and existing["size_bytes"] == stat.st_size and existing["modified_ns"] == stat.st_mtime_ns:
                    skipped += 1
                    continue
                try:
                    content = self._extract(item)
                except (OSError, ValueError):
                    continue
                digest = hashlib.sha256(content.encode("utf-8", errors="replace")).hexdigest()
                chunks = self._chunks(content)
                if existing:
                    doc_id = existing["id"]
                    db.execute("DELETE FROM knowledge_chunks WHERE document_id=?", (doc_id,))
                    db.execute("""
                        UPDATE knowledge_documents SET size_bytes=?, modified_ns=?,
                        content_hash=?, indexed_at=? WHERE id=?
                    """, (stat.st_size, stat.st_mtime_ns, digest, now, doc_id))
                else:
                    cur = db.execute("""
                        INSERT INTO knowledge_documents(path,size_bytes,modified_ns,content_hash,indexed_at)
                        VALUES(?,?,?,?,?)
                    """, (rel, stat.st_size, stat.st_mtime_ns, digest, now))
                    doc_id = cur.lastrowid
                for number, chunk in enumerate(chunks):
                    db.execute("""
                        INSERT INTO knowledge_chunks(document_id,path,chunk_no,content)
                        VALUES(?,?,?,?)
                    """, (doc_id, rel, number, chunk))
                    chunks_added += 1
                indexed += 1
            # Prune stale rows only after a complete scan; never infer deletions
            # from a scan truncated by safety limits.
            if not truncated:
                prefix = root.relative_to(self.workspace_root).as_posix()
                if prefix == ".":
                    stale = db.execute("SELECT id,path FROM knowledge_documents").fetchall()
                else:
                    stale = db.execute(
                        "SELECT id,path FROM knowledge_documents WHERE path LIKE ?",
                        (prefix.rstrip("/") + "/%",)
                    ).fetchall()
                for row in stale:
                    if row["path"] not in present:
                        db.execute("DELETE FROM knowledge_chunks WHERE document_id=?", (row["id"],))
                        db.execute("DELETE FROM knowledge_documents WHERE id=?", (row["id"],))
        return {
            "success": True, "root": str(root), "files_indexed": indexed,
            "files_unchanged": skipped, "chunks_added": chunks_added,
            "files_scanned": len(candidates), "max_files": self.MAX_FILES,
            "max_total_bytes": self.MAX_TOTAL_BYTES,
            "retrieval": "SQLite FTS5" if self.fts_available else "SQLite keyword fallback"
        }

    def search(self, query, limit=6):
        query = str(query or "").strip()
        if not query:
            return {"results": [], "query": query}
        limit = max(1, min(int(limit), 12))
        tokens = re.findall(r"[A-Za-z0-9_]{2,}", query)
        if not tokens:
            return {"results": [], "query": query}
        with self._connect() as db:
            rows = []
            if self.fts_available:
                match = " OR ".join('"' + token.replace('"', '""') + '"*' for token in tokens[:12])
                try:
                    rows = db.execute("""
                        SELECT c.path,c.chunk_no,c.content,bm25(knowledge_fts) AS score
                        FROM knowledge_fts f JOIN knowledge_chunks c ON c.id=f.rowid
                        WHERE knowledge_fts MATCH ? ORDER BY score LIMIT ?
                    """, (match, limit)).fetchall()
                except sqlite3.OperationalError:
                    rows = []
            if not rows:
                terms = tokens[:6]
                where = " OR ".join("content LIKE ?" for _ in terms)
                params = [f"%{term}%" for term in terms] + [limit]
                rows = db.execute(
                    f"SELECT path,chunk_no,content,0.0 AS score FROM knowledge_chunks WHERE {where} LIMIT ?",
                    params
                ).fetchall()
        return {
            "query": query,
            "results": [
                {"path": row["path"], "chunk": row["chunk_no"],
                 "content": row["content"][:1800], "score": round(float(row["score"]), 5)}
                for row in rows
            ],
            "count": len(rows),
            "note": "Retrieved local excerpts are evidence; open the source file for full context."
        }


class _Connection:
    def __init__(self, db):
        self.db = db

    def __enter__(self):
        return self.db.__enter__()

    def __exit__(self, exc_type, exc, tb):
        try:
            return self.db.__exit__(exc_type, exc, tb)
        finally:
            self.db.close()
