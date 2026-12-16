@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo PRIME virtual environment not found.
  pause
  exit /b 1
)
echo [1/3] Python syntax check...
venv\Scripts\python.exe -m py_compile prime_core.py core\error_journal.py core\memory_store.py core\rag_store.py capabilities\capability_tools.py capabilities\capability_registry.py capabilities\desktop_tools.py capabilities\document_writer.py capabilities\filesystem_tools.py interface\voice.py capabilities\controlled_terminal.py core\permission_manager.py core\progressive_loader.py core\tool_registry.py core\tool_catalog.py capabilities\scripts\prime_diagnostics.py
if errorlevel 1 goto failed
echo [2/3] Automated capability tests...
venv\Scripts\python.exe -m unittest discover -s resources\tests -v
if errorlevel 1 goto failed
echo [3/3] Runtime diagnostics...
venv\Scripts\python.exe capabilities\scripts\prime_diagnostics.py
if errorlevel 1 goto failed
echo.
echo PRIME checks completed.
pause
exit /b 0
:failed
echo.
echo PRIME checks failed. Review the error above.
pause
exit /b 1
