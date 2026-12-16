from pathlib import Path
import shutil, re, ast

root = Path(r"D:\Recieve\project_ava")
resources = root / "resources"
resources.mkdir(exist_ok=True)

# Consolidate the requested reference/support material.
for name in ("tests", "benchmarks", "models", "backups", "docs"):
    src, dst = root / name, resources / name
    if src.exists():
        if dst.exists(): raise FileExistsError(dst)
        shutil.move(str(src), str(dst))

# Move shared runtime state alongside capabilities.
data_src, data_dst = root / "data", root / "capabilities" / "data"
if data_src.exists():
    data_dst.parent.mkdir(exist_ok=True)
    if data_dst.exists(): raise FileExistsError(data_dst)
    shutil.move(str(data_src), str(data_dst))

# Split operational scripts by the subsystem they serve.
scripts = root / "scripts"
cap_scripts = root / "capabilities" / "scripts"
int_scripts = root / "prime_workspace" / "integrations" / "scripts"
cap_scripts.mkdir(parents=True, exist_ok=True)
int_scripts.mkdir(parents=True, exist_ok=True)
cap_names = {"prime_diagnostics.py", "kokoro_audition.py", "voice_setup.py"}
int_names = {"connect_calendar.py", "connect_drive.py", "connect_gmail.py", "connect_telegram.py", "run_integrations_mcp.py"}
if scripts.exists():
    for p in list(scripts.iterdir()):
        if p.is_dir() and p.name == "maintenance":
            shutil.move(str(p), str(cap_scripts / "maintenance"))
        elif p.name in cap_names:
            shutil.move(str(p), str(cap_scripts / p.name))
        elif p.name in int_names:
            shutil.move(str(p), str(int_scripts / p.name))
        else:
            q = resources / "quarantine" / "legacy_scripts"
            q.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(q / p.name))
    try: scripts.rmdir()
    except OSError: pass

# Fix project-root calculations for relocated tests and scripts.
for p in list((resources / "tests").glob("*.py")) + list((resources / "benchmarks").glob("*.py")):
    s = p.read_text(encoding="utf-8")
    s = s.replace("Path(__file__).resolve().parents[1]", "Path(__file__).resolve().parents[2]")
    p.write_text(s, encoding="utf-8")
for p in cap_scripts.rglob("*.py"):
    s = p.read_text(encoding="utf-8")
    if p.name == "rollback_incremental_tts.py":
        s = s.replace("Path(__file__).resolve().parents[2]", "Path(__file__).resolve().parents[3]")
    else:
        s = s.replace("Path(__file__).resolve().parents[1]", "Path(__file__).resolve().parents[2]")
    s = s.replace('"data" /', '"capabilities" / "data" /')
    p.write_text(s, encoding="utf-8")
for p in int_scripts.glob("*.py"):
    s = p.read_text(encoding="utf-8")
    s = s.replace("Path(__file__).resolve().parents[1]", "Path(__file__).resolve().parents[3]")
    s = s.replace('"data" /', '"capabilities" / "data" /')
    p.write_text(s, encoding="utf-8")

# Update runtime state/model paths and connector guidance.
for p in [root / "prime_core.py", root / "interface" / "voice.py"]:
    s = p.read_text(encoding="utf-8")
    s = s.replace('PROJECT_DIR / "data" /', 'PROJECT_DIR / "capabilities" / "data" /')
    s = s.replace('PROJECT_DIR / "data"', 'PROJECT_DIR / "capabilities" / "data"')
    s = s.replace('"data/prime_memory.sqlite3"', '"capabilities/data/prime_memory.sqlite3"')
    s = s.replace('parents[1] / "data" /', 'parents[1] / "capabilities" / "data" /')
    s = s.replace('parents[1] / "models" /', 'parents[1] / "resources" / "models" /')
    p.write_text(s, encoding="utf-8")
for p in (root / "prime_workspace" / "integrations").glob("*.py"):
    s = p.read_text(encoding="utf-8")
    s = s.replace('PROJECT_DIR / "data" /', 'PROJECT_DIR / "capabilities" / "data" /')
    s = s.replace('ROOT / "data" /', 'ROOT / "capabilities" / "data" /')
    s = s.replace('data/gmail/', 'capabilities/data/gmail/')
    s = s.replace('data/telegram/', 'capabilities/data/telegram/')
    s = s.replace('scripts/connect_', 'prime_workspace/integrations/scripts/connect_')
    p.write_text(s, encoding="utf-8")

# Update environment defaults and ignore rules.
p = root / ".env.example"
if p.exists():
    s = p.read_text(encoding="utf-8").replace("PRIME_MEMORY_DB=data/", "PRIME_MEMORY_DB=capabilities/data/").replace("PRIME_PIPER_MODEL=models/", "PRIME_PIPER_MODEL=resources/models/")
    p.write_text(s, encoding="utf-8")
p = root / ".gitignore"
s = p.read_text(encoding="utf-8")
s = s.replace("data/\n", "capabilities/data/\n").replace("models/\n", "resources/models/\n").replace("backups/\n", "resources/backups/\n")
s = s.replace("data/kokoro_audition/", "capabilities/data/kokoro_audition/").replace("data/telegram/", "capabilities/data/telegram/")
p.write_text(s, encoding="utf-8")

# Update batch test runner.
p = root / "test_prime.bat"
s = p.read_text(encoding="utf-8")
s = s.replace("scripts\\prime_diagnostics.py", "capabilities\\scripts\\prime_diagnostics.py")
s = s.replace("-s tests", "-s resources\\tests")
s = s.replace("venv\\Scripts\\python.exe scripts\\prime_diagnostics.py", "venv\\Scripts\\python.exe capabilities\\scripts\\prime_diagnostics.py")
p.write_text(s, encoding="utf-8")

# Repair documentation references.
for p in (resources / "docs").glob("*.md"):
    s = p.read_text(encoding="utf-8")
    s = s.replace("scripts\\connect_", "prime_workspace\\integrations\\scripts\\connect_")
    s = s.replace("scripts/connect_", "prime_workspace/integrations/scripts/connect_")
    s = s.replace("scripts\\prime_diagnostics.py", "capabilities\\scripts\\prime_diagnostics.py")
    s = s.replace("scripts/prime_diagnostics.py", "capabilities/scripts/prime_diagnostics.py")
    s = s.replace("scripts\\\\connect_", "prime_workspace\\\\integrations\\\\scripts\\\\connect_")
    s = s.replace("tests -v", "resources/tests -v")
    s = s.replace("tests\\", "resources\\tests\\")
    s = s.replace("data/gmail/", "capabilities/data/gmail/")
    p.write_text(s, encoding="utf-8")
# Update root README references, if present.
p = root / "README.md"
if p.exists():
    s = p.read_text(encoding="utf-8")
    s = s.replace("scripts/prime_diagnostics.py", "capabilities/scripts/prime_diagnostics.py")
    s = s.replace("scripts\\prime_diagnostics.py", "capabilities\\scripts\\prime_diagnostics.py")
    s = s.replace("tests/", "resources/tests/")
    p.write_text(s, encoding="utf-8")

# Move the one-off organizer itself out of the project root.
organizer = root / "reorganize_python_files.py"
if organizer.exists():
    q = resources / "quarantine"
    q.mkdir(exist_ok=True)
    shutil.move(str(organizer), str(q / organizer.name))
# Move stray startup test log to quarantine, preserving it.
log = root / "startup_compact_test.log"
if log.exists():
    q = resources / "quarantine"
    q.mkdir(exist_ok=True)
    shutil.move(str(log), str(q / log.name))

# Validate Python syntax in active code.
errors = []
for p in root.rglob("*.py"):
    rel = p.relative_to(root)
    if any(part in {"venv", "__pycache__"} for part in rel.parts): continue
    if "backups" in rel.parts: continue
    try: ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
    except Exception as e: errors.append((str(rel), str(e)))
print("RESOURCE_DIRS:", sorted(p.name for p in resources.iterdir()))
print("CAPABILITY_DIRS:", sorted(p.name for p in (root / "capabilities").iterdir()))
print("INTEGRATION_SCRIPTS:", sorted(p.name for p in int_scripts.glob("*.py")))
print("CAPABILITY_SCRIPTS:", sorted(p.name for p in cap_scripts.glob("*.py")))
print("SYNTAX_ERRORS:", errors)
