import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from capabilities.capability_tools import PrimeCapabilities
from core.permission_manager import PermissionManager
from capabilities.controlled_terminal import ControlledTerminal
from capabilities.desktop_tools import process_details, list_windows


class CapabilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.workspace = self.root / "workspace"
        self.project = self.root / "project"
        self.workspace.mkdir()
        self.project.mkdir()
        self.cap = PrimeCapabilities(self.workspace, self.project)

    def tearDown(self):
        self.temp.cleanup()

    def test_workspace_file_operations_and_backups(self):
        self.cap.mutate("create_file", {"path": "note.txt", "content": "first\n"})
        self.cap.mutate("edit_file", {"path": "note.txt", "content": "second\n"})
        self.assertEqual((self.workspace / "note.txt").read_text(), "second\n")
        self.assertEqual((self.workspace / "note.txt.prime.bak").read_text(), "first\n")
        self.cap.mutate("copy_file", {"source": "note.txt", "destination": "copy.txt"})
        self.cap.mutate("move_file", {"source": "copy.txt", "destination": "moved.txt"})
        self.assertTrue((self.workspace / "moved.txt").exists())
        self.cap.mutate("delete_file", {"path": "moved.txt"})
        self.assertFalse((self.workspace / "moved.txt").exists())

    def test_sensitive_credentials_are_not_read_or_searched(self):
        (self.workspace / ".env").write_text("TOKEN=not-for-the-model")
        with self.assertRaises(PermissionError):
            self.cap._read(self.workspace / ".env")
        from capabilities.filesystem_tools import FileAccess
        files = FileAccess(self.workspace)
        with self.assertRaises(PermissionError):
            files.read_file(".env")
        self.assertFalse(self.cap.search_files("not-for-the-model")["results"])

    def test_path_traversal_is_blocked(self):
        with self.assertRaises(PermissionError):
            self.cap._path("../outside.txt")

    def test_project_patch_resolves_workspace_relative_target(self):
        target_dir = self.workspace / "site"
        target_dir.mkdir()
        target = target_dir / "index.html"
        target.write_text("<h1>Before</h1>\n", encoding="utf-8")
        proposal = self.cap.propose_patch(
            "site/index.html", "update heading", "<h1>After</h1>\n"
        )
        self.assertEqual(Path(proposal["path"]).resolve(), target.resolve())
        preview = self.cap.preview_mutation("apply_patch", {"patch_id": proposal["patch_id"]})
        self.assertIn("-<h1>Before</h1>", preview["diff"])
        self.cap.mutate("apply_patch", {"patch_id": proposal["patch_id"]})
        self.assertEqual(target.read_text(encoding="utf-8"), "<h1>After</h1>\n")
        self.assertEqual(Path(str(target) + ".prime.bak").read_text(encoding="utf-8"),
                         "<h1>Before</h1>\n")

    def test_patch_requires_preview_and_preserves_backup(self):
        source = self.project / "sample.py"
        source.write_text("value = 1\n")
        proposal = self.cap.propose_patch(str(source), "change value", "value = 2\n")
        preview = self.cap.preview_mutation("apply_patch", {"patch_id": proposal["patch_id"]})
        self.assertIn("-value = 1", preview["diff"])
        self.cap.mutate("apply_patch", {"patch_id": proposal["patch_id"]})
        self.assertEqual(source.read_text(), "value = 2\n")
        self.assertEqual(Path(str(source) + ".prime.bak").read_text(), "value = 1\n")

    def test_docx_create_and_read(self):
        self.cap.create_document("sample.docx", "docx", "PRIME document\nSecond line")
        self.assertTrue(zipfile.is_zipfile(self.workspace / "sample.docx"))
        result = self.cap.read_docx("sample.docx")
        self.assertIn("PRIME document", result["paragraphs"][0])

    def test_pdf_create_and_read(self):
        self.cap.create_document("sample.pdf", "pdf", "PRIME PDF\nSecond line")
        result = self.cap.read_pdf("sample.pdf")
        extracted = " ".join(page["text"] for page in result.get("pages", []))
        self.assertIn("PRIME PDF", extracted)

    def test_xlsx_sheet_and_range_extraction(self):
        workbook = self.workspace / "book.xlsx"
        with zipfile.ZipFile(workbook, "w") as archive:
            archive.writestr("xl/workbook.xml",
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Data" sheetId="1" r:id="rId1"/></sheets></workbook>')
            archive.writestr("xl/_rels/workbook.xml.rels",
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
            archive.writestr("xl/sharedStrings.xml",
                '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><t>Name</t></si><si><t>Score</t></si><si><t>A</t></si><si><t>B</t></si></sst>')
            archive.writestr("xl/worksheets/sheet1.xml",
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row><row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2"><v>10</v></c></row><row r="3"><c r="A3" t="s"><v>3</v></c><c r="B3"><v>20</v></c></row></sheetData></worksheet>')
        result = self.cap.read_xlsx("book.xlsx", "Data", "B2:B3")
        self.assertEqual([row[0]["value"] for row in result["rows"]], ["10", "20"])
        self.assertEqual(result["selected_sheet"], "Data")

    def test_csv_analysis(self):
        (self.workspace / "data.csv").write_text("name,score\nA,10\nB,20\n")
        result = self.cap.analyze_csv("data.csv")
        self.assertEqual(result["columns"], ["name", "score"])
        self.assertEqual(result["rows_sampled"], 2)

    def test_external_folder_grant_is_session_scoped_and_read_only(self):
        external = self.root / "external"
        external.mkdir()
        (external / "outside.txt").write_text("approved read")
        from capabilities.filesystem_tools import FileAccess
        files = FileAccess(self.workspace)
        cap = PrimeCapabilities(self.workspace, self.project, files)
        cap.request_path_access(str(external), ["read", "list", "search"], "unit test")
        self.assertEqual(files.read_file(str(external / "outside.txt"))["content"], "approved read")
        with self.assertRaises(PermissionError):
            cap.mutate("edit_file", {"path": str(external / "outside.txt"), "content": "blocked"})

        list_only = self.root / "list-only"
        list_only.mkdir()
        (list_only / "private.txt").write_text("not granted for reading")
        cap.request_path_access(str(list_only), ["list"], "list-only test")
        self.assertTrue(files.list_directory(str(list_only))["entries"])
        with self.assertRaises(PermissionError):
            files.read_file(str(list_only / "private.txt"))

    def test_ai_server_is_excluded_from_project_access(self):
        target = self.project / "AI_Server.py"
        target.write_text("secret separate project")
        with self.assertRaises(PermissionError):
            self.cap._path(str(target), project=True)
        workspace_target = self.workspace / "AI_Server.py"
        workspace_target.write_text("separate project content")
        from capabilities.filesystem_tools import FileAccess
        with self.assertRaises(PermissionError):
            FileAccess(self.workspace).read_file("AI_Server.py")
        with self.assertRaises(PermissionError):
            self.cap._read(workspace_target)

    def test_read_symbol_finds_python_and_javascript_definitions(self):
        (self.project / "symbols.py").write_text(
            "def target_symbol():\n    return 1\n\nclass TargetClass:\n    pass\n",
            encoding="utf-8",
        )
        (self.project / "symbols.js").write_text(
            "const targetValue = 1;\nfunction targetFunction() {}\n",
            encoding="utf-8",
        )
        function_result = self.cap.read_symbol("target_symbol", str(self.project))
        class_result = self.cap.read_symbol("TargetClass", str(self.project))
        js_result = self.cap.read_symbol("targetFunction", str(self.project))
        self.assertEqual(len(function_result["definitions"]), 1)
        self.assertEqual(len(class_result["definitions"]), 1)
        self.assertEqual(len(js_result["definitions"]), 1)

    def test_private_web_addresses_are_blocked(self):
        for url in ("http://127.0.0.1/", "http://169.254.169.254/"):
            with self.assertRaises(PermissionError):
                self.cap._validate_public_url(url)

    def test_permission_is_exact_and_one_use(self):
        manager = PermissionManager(self.root / "audit.jsonl")
        args = {"path": "x.txt", "content": "data"}
        self.assertEqual(manager.evaluate("create_file", args)["decision"], "approval_required")
        manager.approve_once("create_file", args, confirmed_by_user=True)
        self.assertEqual(manager.evaluate("create_file", args)["decision"], "allow")
        self.assertEqual(manager.evaluate("create_file", args)["decision"], "approval_required")
        lines = (self.root / "audit.jsonl").read_text().splitlines()
        self.assertTrue(all(isinstance(json.loads(line), dict) for line in lines))

    def test_system_settings_and_system_file_deletion_are_prohibited(self):
        manager = PermissionManager(self.root / "policy.jsonl")
        terminal = ControlledTerminal(manager)
        self.assertEqual(manager.evaluate("delete_system_file", {})["decision"], "deny")
        self.assertEqual(terminal.execute("change_system_settings")["error_type"], "deny")
        self.assertEqual(terminal.execute("delete_system_files")["error_type"], "deny")

    def test_desktop_process_controls_block_system_pids(self):
        with self.assertRaises(PermissionError):
            process_details(4)
        result = list_windows()
        self.assertIn("available", result)

    def test_terminal_is_allowlisted_not_arbitrary_shell(self):
        result = self.cap.terminal_run("python_version", [], ".")
        self.assertIn("returncode", result)
        with self.assertRaises(PermissionError):
            self.cap.terminal_run("powershell", ["-Command", "whoami"], ".")

    def test_create_directory_preview_and_approval(self):
        target = self.workspace / "new-project"
        args = {"path": "new-project"}
        preview = self.cap.preview_mutation("create_directory", args)
        self.assertEqual(Path(preview["target"]).resolve(), target.resolve())
        self.assertFalse(target.exists())
        result = self.cap.mutate("create_directory", args)
        self.assertTrue(result["success"])
        self.assertTrue(target.is_dir())

    def test_create_directory_rejects_existing_target(self):
        target = self.workspace / "already-here"
        target.mkdir()
        with self.assertRaises(FileExistsError):
            self.cap.preview_mutation("create_directory", {"path": "already-here"})


if __name__ == "__main__":
    unittest.main()
