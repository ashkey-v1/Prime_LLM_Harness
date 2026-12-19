import tempfile
import unittest
from pathlib import Path

from tools import ToolExecutor
from workspace_tools import GENERATE_FILE_TOOL, WRITE_TOOL, WorkspaceTools, register_workspace_tools


class WorkspaceToolsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "workspace"
        self.workspace = WorkspaceTools(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_list_create_read_and_info(self):
        created = self.workspace.write({
            "operation": "create_file", "path": "site/index.html",
            "content": "<h1>PRIME</h1>"
        })
        self.assertTrue(created["ok"])
        listing = self.workspace.read({"operation": "list_directory", "path": "site"})
        self.assertEqual(listing["entries"][0]["name"], "index.html")
        read = self.workspace.read({"operation": "read_file", "path": "site/index.html"})
        self.assertEqual(read["content"], "<h1>PRIME</h1>")
        info = self.workspace.read({"operation": "get_file_info", "path": "site/index.html"})
        self.assertEqual(info["type"], "file")

    def test_edit_file_replaces_inclusive_line_range(self):
        self.workspace.write({"operation": "create_file", "path": "a.txt", "content": "one\ntwo\nthree\n"})
        self.workspace.write({
            "operation": "edit_file", "path": "a.txt",
            "line_start": 2, "line_end": 2, "content": "changed"
        })
        self.assertEqual(self.workspace.read({"operation": "read_file", "path": "a.txt"})["content"], "one\nchanged\nthree\n")

    def test_edit_preserves_windows_crlf_newlines(self):
        target = self.root / "windows.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"first\r\nsecond\r\nthird\r\n")
        self.workspace.write({
            "operation": "edit_file", "path": "windows.txt",
            "line_start": 2, "line_end": 2, "content": "updated"
        })
        self.assertEqual(target.read_bytes(), b"first\r\nupdated\r\nthird\r\n")

    def test_workspace_root_cannot_be_deleted(self):
        with self.assertRaises(PermissionError):
            self.workspace.write({"operation": "delete_file", "path": "."})
        self.assertTrue(self.root.is_dir())

    def test_replace_append_copy_move_and_delete(self):
        self.workspace.write({"operation": "create_file", "path": "a.txt", "content": "alpha alpha"})
        result = self.workspace.write({
            "operation": "replace_text", "path": "a.txt",
            "old_text": "alpha", "new_text": "beta", "count": 0
        })
        self.assertEqual(result["replacements"], 2)
        self.workspace.write({"operation": "append_file", "path": "a.txt", "content": "!"})
        self.workspace.write({"operation": "copy_file", "source": "a.txt", "destination": "b.txt"})
        self.workspace.write({"operation": "move_file", "source": "b.txt", "destination": "folder/b.txt"})
        self.assertTrue((self.root / "folder" / "b.txt").is_file())
        self.workspace.write({"operation": "delete_file", "path": "folder/b.txt"})
        self.assertFalse((self.root / "folder" / "b.txt").exists())

    def test_search_finds_content_and_respects_limit(self):
        self.workspace.write({"operation": "create_file", "path": "a.txt", "content": "needle\nneedle"})
        result = self.workspace.read({"operation": "search_files", "query": "needle", "max_results": 1})
        self.assertEqual(len(result["matches"]), 1)
        self.assertTrue(result["truncated"])

    def test_path_traversal_is_denied_without_approval(self):
        with self.assertRaises(PermissionError):
            self.workspace.read({"operation": "read_file", "path": "../outside.txt"})

    def test_outside_path_requires_and_obeys_explicit_approval(self):
        outside = Path(self.temp.name) / "outside.txt"
        outside.write_text("approved", encoding="utf-8")
        seen = []
        workspace = WorkspaceTools(self.root, lambda name, args: seen.append((name, args)) or True)
        result = workspace.read({"operation": "read_file", "path": str(outside)})
        self.assertEqual(result["content"], "approved")
        self.assertEqual(seen[0][0], "workspace_path_outside_root")

    def test_terminal_tool_is_always_approval_gated(self):
        executor = ToolExecutor(approval_callback=lambda name, args: False)
        register_workspace_tools(executor, self.root, lambda name, args: False)
        self.assertTrue(executor.requires_approval("terminal_run"))
        result = executor.execute("terminal_run", {"command": "echo should-not-run"})
        self.assertFalse(result["ok"])
        self.assertIn("not approved", result["error"])

    def test_write_schema_requires_path_and_advertises_supported_operations(self):
        schema = WRITE_TOOL["function"]["parameters"]
        self.assertIn("path", schema["required"])
        self.assertIn("replace_text", schema["properties"]["operation"]["enum"])
        self.assertIn("delete_file", schema["properties"]["operation"]["enum"])

    def test_tools_register_file_generation_when_generator_is_available(self):
        executor = ToolExecutor()
        register_workspace_tools(
            executor, self.root,
            generate_content=lambda instructions, **kwargs: "<html>generated</html>",
        )
        names = {item["function"]["name"] for item in executor.definitions}
        self.assertEqual(
            names,
            {"workspace_read", "workspace_write", "workspace_generate_file", "terminal_run"},
        )

    def test_generate_file_uses_separate_generator_and_verifies_output(self):
        calls = []
        def generator(instructions, **kwargs):
            calls.append((instructions, kwargs))
            return "<!doctype html>\\n" + ("x" * 50000)

        result = self.workspace.generate_file(
            {"path": "site/index.html", "instructions": "Build a complete landing page."},
            generator,
        )
        saved = (self.root / "site" / "index.html").read_text(encoding="utf-8")
        self.assertTrue(result["ok"])
        self.assertGreater(result["bytes"], 50000)
        self.assertEqual(saved, "<!doctype html>\\n" + ("x" * 50000))
        self.assertEqual(calls[0][0], "Build a complete landing page.")
        self.assertNotIn("max_tokens", calls[0][1])
        self.assertEqual(calls[0][1]["context"], "")

    def test_generate_file_failure_does_not_replace_existing_file(self):
        target = self.root / "existing.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("known-good", encoding="utf-8")

        def broken_generator(instructions, **kwargs):
            raise RuntimeError("generation interrupted")

        with self.assertRaisesRegex(RuntimeError, "interrupted"):
            self.workspace.generate_file(
                {"path": "existing.html", "instructions": "Regenerate", "overwrite": True},
                broken_generator,
            )
        self.assertEqual(target.read_text(encoding="utf-8"), "known-good")

    def test_generate_file_refuses_overwrite_by_default_and_enforces_workspace(self):
        target = self.root / "existing.html"
        target.write_text("known-good", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            self.workspace.generate_file(
                {"path": "existing.html", "instructions": "Regenerate"},
                lambda instructions, **kwargs: "new",
            )
        with self.assertRaises(PermissionError):
            self.workspace.generate_file(
                {"path": "../outside.html", "instructions": "Generate"},
                lambda instructions, **kwargs: "new",
            )

    def test_generate_file_schema_is_small_and_does_not_accept_content(self):
        schema = GENERATE_FILE_TOOL["function"]["parameters"]
        self.assertIn("instructions", schema["required"])
        self.assertNotIn("content", schema["properties"])
        self.assertEqual(
            GENERATE_FILE_TOOL["function"]["name"],
            "workspace_generate_file",
        )

    def test_tools_register_as_three_capabilities_without_optional_generator(self):
        executor = ToolExecutor(approval_callback=lambda name, args: False)
        register_workspace_tools(executor, self.root)
        names = {item["function"]["name"] for item in executor.definitions}
        self.assertEqual(names, {"workspace_read", "workspace_write", "terminal_run"})


if __name__ == "__main__":
    unittest.main()
