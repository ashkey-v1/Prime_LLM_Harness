# PRIME

PRIME is a local-first personal AI assistant built around a locally hosted, OpenAI-compatible language model. The current repository contains the PRIME V1 implementation; PRIME V2 will be developed separately.

## Requirements

- Windows 10/11
- Python version compatible with the packages in `requirements.txt`
- A locally installed `llama-server.exe` build
- A compatible GGUF model
- Optional: Google API credentials for Gmail, Drive, and Calendar integrations; Telegram bot credentials if Telegram is enabled

## Local setup

1. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Create your local configuration:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` for your local model endpoint, workspace, voice settings, and optional integrations. Never commit the real `.env` file or provider credentials.

4. Start a compatible local model server. The default endpoint in `.env.example` is `http://127.0.0.1:9931`. The included `start_llama_server.bat` is an example launcher; edit its llama.cpp executable path for your machine.

5. Start PRIME:

   ```powershell
   .\start_prime.bat
   ```

6. Run automated checks:

   ```powershell
   .\test_prime.bat
   ```

## Project layout

- `prime_core.py` — main application entry point and conversation loop.
- `core/` — memory/RAG, permissions, tool catalogue/registry, and error journal.
- `capabilities/` — filesystem, terminal, desktop, document, and capability implementations.
- `interface/` — terminal UI and voice input/output.
- `prime_workspace/integrations/` — Gmail, Drive, Calendar, and Telegram connectors.
- `prime_workspace/skills/` — on-demand skill library.
- `resources/tests/` — automated tests.
- `resources/benchmarks/` — benchmark harness and recorded results.
- `resources/docs/` — architecture and operating/testing documentation.

## Security and repository boundaries

- Keep `.env`, OAuth client secrets, access tokens, Telegram bot tokens, and other credentials private.
- Runtime databases, logs, local integration state, model weights, virtual environments, and backups are excluded by `.gitignore`.
- `.env.example` contains configuration names and safe example defaults only. Replace values locally as needed.
- `AI_Server.py` belongs to a separate project and is intentionally excluded from this PRIME repository.
- Do not commit personal workspace data or provider authentication state.

## Project status

This repository preserves the existing PRIME V1 codebase for reference. PRIME V2 is intended to be a clean, separately designed implementation rather than an in-place rewrite of this codebase.
