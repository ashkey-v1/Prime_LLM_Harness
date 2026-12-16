@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo PRIME virtual environment not found.
  pause
  exit /b 1
)
echo Checking PRIME Python modules...
venv\Scripts\python.exe -m py_compile prime_core.py capabilities\capability_tools.py capabilities\capability_registry.py capabilities\desktop_tools.py capabilities\document_writer.py capabilities\filesystem_tools.py core\memory_store.py interface\voice.py capabilities\controlled_terminal.py core\permission_manager.py core\progressive_loader.py core\tool_registry.py core\tool_catalog.py prime_workspace\integrations\gmail.py
if errorlevel 1 (
  echo A Python syntax check failed. PRIME was not started.
  pause
  exit /b 1
)
echo Starting PRIME. Start llama-server separately at the URL configured in .env.
venv\Scripts\python.exe prime_core.py
