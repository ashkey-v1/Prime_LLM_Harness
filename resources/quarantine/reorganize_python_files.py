from pathlib import Path
import shutil, zipfile, re, ast

root = Path(r"D:\Recieve\project_ava")
backup_dir = root / "backups"
backup_dir.mkdir(exist_ok=True)
backup = backup_dir / "pre_python_reorg_20261214.zip"

if not backup.exists():
    excluded = {"venv", "models", "backups", ".git", "__pycache__", ".pytest_cache", "node_modules"}
    with zipfile.ZipFile(backup, "w", zipfile.ZIP_DEFLATED) as z:
        for p in root.rglob("*"):
            if not p.is_file() or any(part in excluded for part in p.relative_to(root).parts) or p.name == ".env":
                continue
            z.write(p, p.relative_to(root))

groups = {
    "core": ["context_manager.py", "error_journal.py", "memory_store.py", "permission_manager.py", "rag_store.py", "progressive_loader.py", "tool_catalog.py", "tool_registry.py"],
    "capabilities": ["capability_registry.py", "capability_tools.py", "controlled_terminal.py", "desktop_tools.py", "document_writer.py", "filesystem_tools.py"],
    "interface": ["terminal_ui.py", "voice.py"],
}
for folder in groups:
    (root / folder).mkdir(exist_ok=True)
    init = root / folder / "__init__.py"
    if not init.exists():
        init.write_text('"""PRIME package."""\n', encoding="utf-8")

mapping = {}
for folder, names in groups.items():
    for name in names:
        src = root / name
        if not src.exists():
            raise FileNotFoundError(src)
        dst = root / folder / name
        if dst.exists():
            raise FileExistsError(dst)
        shutil.move(str(src), str(dst))
        mapping[name[:-3]] = folder + "." + name[:-3]

for p in root.rglob("*.py"):
    rel = p.relative_to(root)
    if any(part in {"venv", "backups", "models", "__pycache__"} for part in rel.parts):
        continue
    try:
        src = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    updated = src
    for old, new in mapping.items():
        updated = re.sub(r"(?m)^(\s*from\s+)" + re.escape(old) + r"(\s+import\s+)", lambda m: m.group(1) + new + m.group(2), updated)
        updated = re.sub(r"(?m)^(\s*import\s+)" + re.escape(old) + r"(?=\s|,|$)", lambda m: m.group(1) + new, updated)
    if p.name == "voice.py":
        updated = updated.replace('Path(__file__).resolve().parent / "data" / "errors.jsonl"', 'Path(__file__).resolve().parents[1] / "data" / "errors.jsonl"')
        updated = updated.replace('Path(__file__).resolve().parent / "models" / "tts" / "en_US-danny-low.onnx"', 'Path(__file__).resolve().parents[1] / "models" / "tts" / "en_US-danny-low.onnx"')
        updated = updated.replace('model_setting = Path(__file__).resolve().parent / model_setting', 'model_setting = Path(__file__).resolve().parents[1] / model_setting')
    if updated != src:
        p.write_text(updated, encoding="utf-8")

for name in ("start_prime.bat", "test_prime.bat"):
    p = root / name
    s = p.read_text(encoding="utf-8")
    for old, new in mapping.items():
        s = s.replace(old + ".py", new.replace(".", "\\") + ".py")
    p.write_text(s, encoding="utf-8")

q = root / "resources" / "quarantine"
q.mkdir(parents=True, exist_ok=True)
for name in ("prime_core.py.failed_wrapper", "prime_core.py.terminal_patch_failed", "prime_core.recovered_candidate.py"):
    src = root / name
    if src.exists():
        shutil.move(str(src), str(q / name))

errors = []
for p in root.rglob("*.py"):
    rel = p.relative_to(root)
    if any(part in {"venv", "backups", "models", "__pycache__"} for part in rel.parts):
        continue
    try:
        ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
    except Exception as e:
        errors.append((str(rel), str(e)))

print("BACKUP:", backup, backup.stat().st_size)
for folder, names in groups.items():
    print(folder + ":", ", ".join(names))
print("QUARANTINED:", [p.name for p in q.iterdir()])
print("SYNTAX_ERRORS:", errors)
