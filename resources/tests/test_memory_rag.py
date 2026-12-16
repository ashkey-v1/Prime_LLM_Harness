import sqlite3
import tempfile
import unittest
from pathlib import Path

from core.memory_store import MemoryStore
from core.rag_store import KnowledgeBase
from core.permission_manager import PermissionManager
from core.tool_registry import ToolRegistry
from core.progressive_loader import ProgressiveLoader


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "prime.sqlite3"
        self.store = MemoryStore(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_persists_and_searches_memory(self):
        saved = self.store.remember(
            "The ORBIT project monitors room temperature and humidity.",
            category="project", tags=["iot", "orbit"]
        )
        self.assertTrue(saved["saved"])
        found = self.store.search("ORBIT humidity")
        self.assertEqual(len(found["memories"]), 1)
        self.assertEqual(found["memories"][0]["category"], "project")
        self.assertIn("iot", found["memories"][0]["tags"])

    def test_duplicate_memory_is_not_inserted_twice(self):
        self.store.remember("Preferred language is Python.")
        duplicate = self.store.remember(" preferred language is python. ")
        self.assertTrue(duplicate["duplicate"])
        self.assertEqual(len(self.store.recent()["memories"]), 1)

    def test_migrates_existing_three_column_memory_database(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "old.sqlite3"
            connection = sqlite3.connect(db)
            connection.execute("""
                CREATE TABLE memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            connection.execute(
                "INSERT INTO memories(content,created_at) VALUES(?,?)",
                ("Legacy PRIME preference: Python", "2026-01-01T00:00:00+00:00")
            )
            connection.commit()
            connection.close()
            migrated = MemoryStore(db)
            result = migrated.search("legacy preference")
            self.assertEqual(len(result["memories"]), 1)
            self.assertEqual(result["memories"][0]["category"], "general")


class KnowledgeBaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp.name) / "workspace"
        self.workspace.mkdir()
        self.db = Path(self.temp.name) / "prime.sqlite3"
        self.kb = KnowledgeBase(self.db, self.workspace)

    def tearDown(self):
        self.temp.cleanup()

    def test_indexes_and_retrieves_local_document_chunks(self):
        docs = self.workspace / "docs"
        docs.mkdir()
        (docs / "iot-notes.md").write_text(
            "# ORBIT sensor calibration\n\n"
            "The temperature sensor requires calibration at room temperature. "
            "Humidity readings should be checked against a reference hygrometer.\n",
            encoding="utf-8"
        )
        result = self.kb.index_directory("docs")
        self.assertEqual(result["files_indexed"], 1)
        found = self.kb.search("temperature sensor calibration")
        self.assertGreaterEqual(found["count"], 1)
        self.assertTrue(found["results"][0]["path"].endswith("iot-notes.md"))
        self.assertIn("calibration", found["results"][0]["content"].lower())

    def test_memory_capability_flow_indexes_then_retrieves_document(self):
        from core.tool_catalog import get_tool

        docs = self.workspace / "docs"
        docs.mkdir()
        (docs / "prime-notes.md").write_text(
            "# PRIME memory architecture\n\n"
            "Conversation cruxes are stored in SQLite memory. "
            "Workspace documents are indexed incrementally and retrieved with FTS5.\n",
            encoding="utf-8",
        )
        registry = ToolRegistry()
        registry.register(get_tool("search_knowledge"), self.kb.search)
        registry.register(get_tool("index_knowledge"), self.kb.index_directory)
        available = ProgressiveLoader(registry).expand(
            ["request_capabilities"], ["memory"]
        )
        self.assertIn("search_knowledge", available["tools_added"])
        self.assertIn("index_knowledge", available["tools_added"])

        indexed = registry.execute("index_knowledge", {"path": "docs"})
        self.assertEqual(indexed["files_indexed"], 1)
        found = registry.execute(
            "search_knowledge", {"query": "conversation cruxes SQLite FTS5"}
        )
        self.assertGreaterEqual(found["count"], 1)
        self.assertTrue(found["results"][0]["path"].endswith("prime-notes.md"))
        self.assertIn("FTS5", found["results"][0]["content"])

    def test_incremental_index_skips_unchanged_files(self):
        (self.workspace / "notes.txt").write_text("PRIME local retrieval test.", encoding="utf-8")
        first = self.kb.index_directory(".")
        second = self.kb.index_directory(".")
        self.assertEqual(first["files_indexed"], 1)
        self.assertEqual(second["files_indexed"], 0)
        self.assertEqual(second["files_unchanged"], 1)

    def test_indexing_rejects_paths_outside_workspace(self):
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        with self.assertRaises(PermissionError):
            self.kb.index_directory(outside)

    def test_excludes_skill_folders_and_hidden_directories(self):
        (self.workspace / "skills").mkdir()
        (self.workspace / "skills" / "secret.md").write_text("Skill instructions", encoding="utf-8")
        (self.workspace / ".private").mkdir()
        (self.workspace / ".private" / "secret.md").write_text("Private hidden content", encoding="utf-8")
        result = self.kb.index_directory(".")
        self.assertEqual(result["files_indexed"], 0)
        self.assertEqual(self.kb.search("instructions hidden content")["count"], 0)



class MemoryAndRoutingPolicyTests(unittest.TestCase):
    def test_memory_group_exposes_memory_and_rag_tools(self):
        registry = ToolRegistry()
        from core.tool_catalog import get_tool
        for name in ("remember", "search_memory", "search_knowledge", "index_knowledge"):
            registry.register(get_tool(name), lambda **kwargs: kwargs)
        result = ProgressiveLoader(registry).expand(
            ["request_capabilities"], ["memory"]
        )
        self.assertEqual(
            set(result["tools_added"]),
            {"remember", "search_memory", "search_knowledge", "index_knowledge"}
        )

    def test_knowledge_search_is_read_only_but_indexing_requires_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            manager = PermissionManager(Path(folder) / "audit.jsonl")
            self.assertEqual(
                manager.evaluate("search_knowledge", {"query": "sensor"})["decision"],
                "allow"
            )
            self.assertEqual(
                manager.evaluate("index_knowledge", {"path": "."})["decision"],
                "approval_required"
            )


if __name__ == "__main__":
    unittest.main()
