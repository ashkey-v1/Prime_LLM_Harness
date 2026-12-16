import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

from capabilities.capability_tools import PrimeCapabilities
from capabilities.filesystem_tools import FileAccess
from core.rag_store import KnowledgeBase


class SensitiveCredentialBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.workspace = self.root / "workspace"
        self.project = self.root / "project"
        self.workspace.mkdir()
        self.project.mkdir()
        self.cap = PrimeCapabilities(self.workspace, self.project)
        self.files = FileAccess(self.workspace)

    def tearDown(self):
        self.temp.cleanup()

    def _make_provider_session(self):
        auth = self.workspace / "integrations" / "provider_session" / "auth_info"
        auth.mkdir(parents=True)
        creds = auth / "creds.json"
        creds.write_text('{"noiseKey":"DO_NOT_EXPOSE_CREDS_MARKER"}', encoding="utf-8")
        app_state = auth / "app-state-sync-key-1.json"
        app_state.write_text('{"keyData":"DO_NOT_EXPOSE_APPSTATE_MARKER"}', encoding="utf-8")
        return auth, creds, app_state

    def test_provider_session_credentials_blocked_from_both_file_readers(self):
        auth, creds, app_state = self._make_provider_session()
        for path in (creds, app_state):
            with self.subTest(path=path.name):
                with self.assertRaises(PermissionError):
                    self.files.read_file(str(path))
                with self.assertRaises(PermissionError):
                    self.cap._read(path)
                with self.assertRaises(PermissionError):
                    self.cap.read_project_file(str(path))

        with self.assertRaises(PermissionError):
            self.files.list_directory(str(auth))

    def test_recursive_search_and_directory_listing_hide_auth_material(self):
        auth, creds, app_state = self._make_provider_session()
        parent = auth.parent
        listing = self.files.list_directory(str(parent))
        self.assertNotIn("auth_info", [entry["name"] for entry in listing["entries"]])

        results = self.cap.search_files("DO_NOT_EXPOSE")
        self.assertEqual(results["results"], [])
        project_view = self.cap.inspect_project(str(self.workspace))
        self.assertNotIn("auth_info", project_view["sample_files"])
        self.assertNotIn("auth_info", project_view["top_level"])

    def test_rag_never_indexes_auth_subtrees_or_credential_files(self):
        auth, creds, app_state = self._make_provider_session()
        (self.workspace / "ordinary.json").write_text(
            '{"note":"ordinary searchable project document"}', encoding="utf-8"
        )
        kb = KnowledgeBase(self.root / "rag.sqlite3", self.workspace)

        with self.assertRaises(PermissionError):
            kb.index_directory(auth)

        result = kb.index_directory(".")
        self.assertEqual(result["files_indexed"], 1)
        self.assertEqual(kb.search("DO_NOT_EXPOSE_CREDS_MARKER")["count"], 0)
        self.assertEqual(kb.search("DO_NOT_EXPOSE_APPSTATE_MARKER")["count"], 0)
        self.assertGreaterEqual(kb.search("ordinary searchable document")["count"], 1)

    def test_existing_credential_rows_are_purged_when_rag_opens(self):
        db_path = self.root / "legacy-rag.sqlite3"
        kb = KnowledgeBase(db_path, self.workspace)
        auth_path = "integrations/provider_session/auth_info/creds.json"
        with kb._connect() as db:
            cursor = db.execute(
                "INSERT INTO knowledge_documents(path,size_bytes,modified_ns,content_hash,indexed_at) VALUES(?,?,?,?,?)",
                (auth_path, 10, 1, hashlib.sha256(b"legacy").hexdigest(), "2026-12-14T00:00:00+00:00"),
            )
            document_id = cursor.lastrowid
            db.execute(
                "INSERT INTO knowledge_chunks(document_id,path,chunk_no,content) VALUES(?,?,?,?)",
                (document_id, auth_path, 0, "LEGACY_CREDENTIAL_LEAK_MARKER"),
            )

        reopened = KnowledgeBase(db_path, self.workspace)
        self.assertEqual(reopened.search("LEGACY_CREDENTIAL_LEAK_MARKER")["count"], 0)
        db = sqlite3.connect(db_path)
        try:
            remaining = db.execute(
                "SELECT COUNT(*) FROM knowledge_documents WHERE path LIKE '%auth_info%'"
            ).fetchone()[0]
        finally:
            db.close()
        self.assertEqual(remaining, 0)


if __name__ == "__main__":
    unittest.main()
