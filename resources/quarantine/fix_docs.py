from pathlib import Path

root = Path(r"D:\Recieve\project_ava")
bs = chr(92)
compile_cmd = "    venv" + bs + "Scripts" + bs + "python.exe -m py_compile prime_core.py core" + bs + "error_journal.py core" + bs + "context_manager.py core" + bs + "memory_store.py core" + bs + "rag_store.py capabilities" + bs + "capability_tools.py capabilities" + bs + "capability_registry.py capabilities" + bs + "desktop_tools.py capabilities" + bs + "document_writer.py capabilities" + bs + "filesystem_tools.py interface" + bs + "voice.py capabilities" + bs + "controlled_terminal.py core" + bs + "permission_manager.py core" + bs + "progressive_loader.py core" + bs + "tool_registry.py core" + bs + "tool_catalog.py capabilities" + bs + "scripts" + bs + "prime_diagnostics.py"
test_cmd = "    venv" + bs + "Scripts" + bs + "python.exe -m unittest discover -s resources" + bs + "tests -v"
diag_cmd = "    venv" + bs + "Scripts" + bs + "python.exe capabilities" + bs + "scripts" + bs + "prime_diagnostics.py"

for p in (root / "resources" / "docs").glob("*.md"):
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if "python.exe -m py_compile" in line:
            lines[i] = compile_cmd
        elif "python.exe -m unittest discover" in line:
            lines[i] = test_cmd
        elif "python.exe" in line and "prime_diagnostics.py" in line:
            lines[i] = diag_cmd
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("DOC_PATHS_UPDATED")
