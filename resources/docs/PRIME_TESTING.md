# Testing and Starting PRIME

## 1. Start the local model server

Run start_llama_server.bat in a separate terminal and enter the full path to the GGUF model you want PRIME to use.

The launcher uses:
- Host: 127.0.0.1
- Port: 9931
- Jinja chat-template support
- Automatic GPU-layer offload

The model file is not bundled with this project. Keep the server terminal open.

## 2. Start PRIME

Run start_prime.bat. PRIME uses the endpoint configured in .env:
http://127.0.0.1:9931/v1

The voice commands and current voice settings are unchanged. PRIME has 63 registered tools out of 65 catalog entries; package installation and unrestricted desktop mouse/keyboard automation remain intentionally unavailable.

## 3. Run the test suite

Run test_prime.bat. The automated suite may grow as capabilities are added. Use:

    venv\Scripts\python.exe -m py_compile prime_core.py core\error_journal.py core\memory_store.py core\rag_store.py capabilities\capability_tools.py capabilities\capability_registry.py capabilities\desktop_tools.py capabilities\document_writer.py capabilities\filesystem_tools.py interface\voice.py capabilities\controlled_terminal.py core\permission_manager.py core\progressive_loader.py core\tool_registry.py core\tool_catalog.py capabilities\scripts\prime_diagnostics.py
    venv\Scripts\python.exe -m unittest discover -s resources\tests -v
    venv\Scripts\python.exe capabilities\scripts\prime_diagnostics.py

## 4. Useful test prompts

- "List the files in my PRIME workspace."
- "Search my workspace for the word configuration."
- "Research the latest llama.cpp server tool-calling documentation and cite the source URLs."
- "Inspect the PRIME project and find where tool calls are dispatched."
- "Analyze this CSV file: [workspace-relative path]."
- "Check my GPU, disk usage and running processes."
- "Load the animation-forge skill and explain its scroll-animation workflow."

For any requested file creation/edit/move/copy/delete, PRIME should show a preview and ask before changing anything. For deletion, type DELETE exactly.

## Current live-model status

The latest diagnostic check confirmed that llama-server is online at http://127.0.0.1:9931 and serving the configured Ternary-Bonsai-2-9B-PTQ1_0.gguf model.

The NVIDIA GeForce RTX 4060 Laptop GPU was detected, Piper is installed, and the configured Piper model is present. Run capabilities/scripts/prime_diagnostics.py to refresh these checks.

A successful health/model-list check confirms server availability; it does not replace a live conversational or model-generated tool-call test.
