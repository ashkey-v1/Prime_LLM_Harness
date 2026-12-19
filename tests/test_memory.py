import tempfile
import unittest
from pathlib import Path

from memory import (
    DuplicateWorkMemoryError,
    MemoryConflictError,
    MemoryNotFoundError,
    MemoryStore,
)


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "memory.db"
        self.store = MemoryStore(self.db_path)

    def tearDown(self):
        self.store.close()
        self.temp_dir.cleanup()

    def test_personal_duplicate_uses_newer_value(self):
        first = self.store.store_memory(
            domain="personal", memory_type="age", subject="user",
            content={"value": 20, "summary": "User is 20."},
        )
        second = self.store.store_memory(
            domain="personal", memory_type="age", subject="user",
            content={"value": 21, "summary": "User is 21."},
        )
        self.assertEqual(second["id"], first["id"])
        self.assertEqual(second["revision"], 2)
        self.assertEqual(second["content"]["value"], 21)

    def test_work_duplicate_requires_model_merge(self):
        first = self.store.store_memory(
            domain="work", memory_type="project_summary", subject="PRIME V2",
            content={"summary": "Local-first assistant."},
        )
        with self.assertRaises(DuplicateWorkMemoryError) as caught:
            self.store.store_memory(
                domain="work", memory_type="project_summary", subject="prime v2",
                content={"summary": "New memory details."},
            )
        self.assertEqual(caught.exception.existing["id"], first["id"])

        merged = self.store.update_memory(
            memory_id=first["id"],
            content={"summary": "Local-first assistant with structured memory."},
            expected_revision=1,
            change_summary="Merged new architecture decisions.",
        )
        self.assertEqual(merged["revision"], 2)
        self.assertIn("structured memory", merged["content"]["summary"])

    def test_stale_revision_is_rejected(self):
        record = self.store.store_memory(
            domain="personal", memory_type="name", subject="user",
            content={"value": "Alex"},
        )
        self.store.update_memory(
            memory_id=record["id"], content={"value": "Alexandra"},
            expected_revision=1, change_summary="Corrected name.",
        )
        with self.assertRaises(MemoryConflictError):
            self.store.update_memory(
                memory_id=record["id"], content={"value": "A."},
                expected_revision=1, change_summary="Stale update.",
            )

    def test_active_summaries_are_separate_and_on_demand(self):
        self.store.update_memory(
            memory_id="active:personal",
            content={"summary": "User prefers Python."},
            expected_revision=0,
            change_summary="Created active personal summary.",
        )
        self.store.update_memory(
            memory_id="active:work",
            content={"summary": "Working on PRIME V2."},
            expected_revision=0,
            change_summary="Created active work summary.",
        )
        active = self.store.retrieve_memory(stage="active")
        self.assertEqual({item["domain"] for item in active}, {"personal", "work"})
        self.assertEqual(
            self.store.retrieve_memory(stage="active", domain="work")[0]["content"]["summary"],
            "Working on PRIME V2.",
        )
        self.assertEqual(self.store.retrieve_memory(stage="extended"), [])

    def test_personal_and_work_have_separate_sqlite_tables(self):
        self.store.store_memory(
            domain="personal", memory_type="preference", subject="user",
            content={"value": "Python"},
        )
        self.store.store_memory(
            domain="work", memory_type="project_summary", subject="PRIME V2",
            content={"summary": "Assistant project."},
        )
        tables = {
            row[0] for row in self.store._db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        self.assertIn("personal_memory", tables)
        self.assertIn("work_memory", tables)
        personal_count = self.store._db.execute(
            "SELECT COUNT(*) FROM personal_memory"
        ).fetchone()[0]
        work_count = self.store._db.execute(
            "SELECT COUNT(*) FROM work_memory"
        ).fetchone()[0]
        self.assertEqual(personal_count, 1)
        self.assertEqual(work_count, 1)

    def test_extended_retrieval_filters_and_searches(self):
        self.store.store_memory(
            domain="work", memory_type="project_summary", subject="PRIME V2",
            content={"summary": "SQLite structured memory and revision merging."},
        )
        self.store.store_memory(
            domain="personal", memory_type="preference", subject="user",
            content={"summary": "Prefers Python."},
        )
        results = self.store.retrieve_memory(
            stage="extended", domain="work", query="revision merging"
        )
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["subject"], "PRIME V2")

    def test_revision_history_preserves_previous_version(self):
        record = self.store.store_memory(
            domain="work", memory_type="project_summary", subject="ORBIT",
            content={"summary": "Initial state."},
        )
        self.store.update_memory(
            memory_id=record["id"], content={"summary": "Updated state."},
            expected_revision=1, change_summary="Updated project status.",
        )
        result = self.store.retrieve_memory(
            stage="extended", subject="ORBIT", include_history=True
        )[0]
        self.assertEqual(result["revision"], 2)
        self.assertEqual(len(result["history"]), 1)
        self.assertEqual(
            result["history"][0]["snapshot"]["content"]["summary"],
            "Initial state.",
        )

    def test_remove_deletes_record_and_revision_history(self):
        record = self.store.store_memory(
            domain="personal", memory_type="preference", subject="user",
            content={"value": "Python"},
        )
        self.store.update_memory(
            memory_id=record["id"], content={"value": "Rust"},
            expected_revision=1, change_summary="Changed preference.",
        )
        self.assertTrue(self.store.remove_memory(memory_id=record["id"]))
        self.assertEqual(self.store.retrieve_memory(stage="extended"), [])
        with self.assertRaises(MemoryNotFoundError):
            self.store.update_memory(
                memory_id=record["id"], content={"value": "Go"},
                expected_revision=2, change_summary="Should fail.",
            )
        self.assertFalse(self.store.remove_memory(memory_id=record["id"]))

    def test_database_persists_after_reopen(self):
        record = self.store.store_memory(
            domain="work", memory_type="project_summary", subject="ORBIT",
            content={"summary": "Room monitor project."},
        )
        self.store.close()
        self.store = MemoryStore(self.db_path)
        retrieved = self.store.retrieve_memory(
            stage="extended", domain="work", subject="ORBIT"
        )
        self.assertEqual(retrieved[0]["id"], record["id"])
        self.assertEqual(retrieved[0]["content"]["summary"], "Room monitor project.")

    def test_invalid_domain_and_non_json_content_are_rejected(self):
        with self.assertRaises(ValueError):
            self.store.store_memory(
                domain="other", memory_type="fact", subject="user",
                content={"value": "x"},
            )
        with self.assertRaises(ValueError):
            self.store.store_memory(
                domain="personal", memory_type="fact", subject="user",
                content={"bad": object()},
            )


if __name__ == "__main__":
    unittest.main()
