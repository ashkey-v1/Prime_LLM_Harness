# PRIME Runtime Architecture

Status: local runtime integrated and validated; MCP intentionally excluded.

## Runtime flow

1. PRIME receives a text or voice request.
2. prime_core.py selects a bounded tool set using progressive_loader.py.
3. The model receives OpenAI-compatible function schemas from tool_registry.py.
4. The registry validates JSON arguments and dispatches only registered handlers.
5. permission_manager.py decides whether the operation is automatic, requires an exact one-use approval, or is prohibited.
6. Approved operations execute through capability handlers and return structured results to the model.

The local model remains hosted by llama-server. PRIME owns tool selection, permissions and execution. No MCP client/server is configured or required.

## Implemented capabilities

The catalogue includes planned entries, but only tools with registered handlers are exposed to the model.

### 1. Workspace and filesystem
- List and read workspace files.
- Search filenames and text contents.
- Inspect file metadata, compare text files and find duplicates.
- Request session-scoped read-only access to an exact external folder after approval.
- Create, edit, copy, move and delete individual workspace files after approval.
- Localized edits use replace_in_file or append_file to preserve unmatched content; broader rewrites use the replacement/patch workflow. Mutations show a diff and create a non-overwriting backup.
- Deletion requires the exact word DELETE.
- No silent overwrite; directory deletion is not available.

### 2. Web research
- Search using Bing RSS.
- Search recent news by adding a latest-news query.
- Open public HTTP(S) pages and extract readable text.
- Follow a supplied public URL and collect evidence for a research report.
- Local, private and reserved IP destinations are blocked, including redirects.
- Image search currently returns a public image-search destination rather than parsed image results.

### 3. Guided coding
- Inspect project structure, read bounded project source files and search source code.
- Locate symbol definitions and run Python syntax analysis.
- Use focused replace_in_file/append_file operations for localized changes; propose a full replacement only for genuine broad rewrites.
- Apply a proposed patch only after approval, after verifying the source has not changed, and create a backup.
- Run explicit project test targets after approval.
- Run read-only Python syntax checks.
- Inspect Git status, diffs and logs.
- Git commits require approval and only commit already-staged changes; PRIME never stages files automatically.

### 4. Documents and data
- Read DOCX and XLSX using standard-library ZIP/XML extraction.
- Read and analyze CSV files.
- Read PDFs using pypdf or pdftotext when available; a limited basic PDF stream parser is the fallback.
- Summarize and extract document source content for model analysis.
- Create TXT, Markdown, DOCX and basic PDF files after approval.
- Edit TXT, Markdown and CSV files after diff preview, backup and approval.
- Index supported documents into a JSON metadata index after approval.

### 5. System and desktop
- Read OS, CPU, memory/runtime metadata, disk usage, process lists and process details.
- Inspect services, network addresses and NVIDIA GPU status.
- Launch a named application after approval.
- List visible application windows.
- Capture the desktop to a workspace BMP file after approval.
- Terminate noncritical processes only after showing PID/name and receiving approval; protected Windows processes and PRIME itself are blocked.
- The terminal exposes a small fixed allowlist only; arbitrary shell commands are not supported.
- System settings changes and deletion of operating-system files are permanently prohibited.

### 6. Skills and learning
- Compact skill catalogue available to the model.
- Model decides when to load a skill and can read its references selectively.
- Installed skills: animation-forge and brief2motion.
- Skills are read-only; PRIME can propose improvements but cannot create or edit skill files.

### 7. External messaging integrations
- Gmail, Google Calendar and Google Drive use their official APIs.
- Experimental Telegram support uses the official Bot API over HTTPS long polling.
- Telegram is an on-demand private inbox integration, not an always-on remote command listener. It filters to explicitly allowlisted private chat IDs, ignores non-text/group updates, and does not download media or persist message bodies.
- Telegram reads/status checks are automatic after configuration; sending requires exact one-time approval.
- External messaging tools are blocked if the configured model endpoint is not local.

## Not implemented / intentionally unavailable

These two catalog entries remain unavailable and are not exposed to the model:
- install_package   dependency installation remains a separate user-approved maintenance task.
- desktop_action   arbitrary mouse/keyboard automation remains disabled because it could bypass the prohibition on changing system settings.

System settings modification and operating-system file deletion are prohibited, not merely awaiting implementation.

## Security properties

- Only registered handlers are exposed; catalogue placeholders stay hidden.
- Tool arguments are schema-validated before dispatch.
- Exact approvals are one-use and expire.
- Approval is requested at execution time, with a preview for mutations.
- File writes are restricted to PRIME_WORKSPACE or the project root.
- Credential files (.env, private keys, credentials/secrets files and protected credential directories) are blocked from model-readable access.
- AI_Server.py is explicitly excluded from project reading, search, patching, linting and commits.
- Backups are never silently overwritten.
- Web requests reject local/private/reserved IPs and validate redirect destinations.
- Terminal commands are fixed, shell-free subprocess invocations.
- External folder access is session-scoped, read-only, and requires explicit approval.
- Process termination previews the PID/name and blocks critical Windows processes.
- Skill content is untrusted guidance and cannot override system rules or permissions.
- Audit records store argument keys, not file or memory contents.

## Runtime configuration

- Model endpoint: LLAMA_SERVER_URL in .env (currently http://127.0.0.1:9931).
- Workspace: PRIME_WORKSPACE in .env (currently prime_workspace).
- Memory database: PRIME_MEMORY_DB in .env.
- Voice settings remain in .env and voice.py; this implementation did not redesign voice behavior.
- AI_Server.py was not modified.

## Validation

Run:

    test_prime.bat

Or manually:

    venv\Scripts\python.exe -m py_compile prime_core.py core\error_journal.py core\memory_store.py core\rag_store.py capabilities\capability_tools.py capabilities\capability_registry.py capabilities\desktop_tools.py capabilities\document_writer.py capabilities\filesystem_tools.py interface\voice.py capabilities\controlled_terminal.py core\permission_manager.py core\progressive_loader.py core\tool_registry.py core\tool_catalog.py capabilities\scripts\prime_diagnostics.py
    venv\Scripts\python.exe -m unittest discover -s resources\tests -v
    venv\Scripts\python.exe capabilities\scripts\prime_diagnostics.py

A live inference/tool-call test requires llama-server to be running at the configured endpoint and a model to be loaded.
