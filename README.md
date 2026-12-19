# PRIME V2

A clean, independent implementation of PRIME, developed separately from the preserved V1 codebase.

## Principles

- The model is PRIME's brain; the harness provides context, capability access, execution, and verified results.
- Keep the runtime local-first and small. Add complexity only when it solves a demonstrated need.
- Do not duplicate capability descriptions in the system prompt and API schema.
- Never start, stop, or configure the llama.cpp server from this project.

## Memory design

- **Active memory:** compact personal/work summaries loaded at conversation start.
- **Extended memory:** detailed structured SQLite records retrieved only when the model requests them.
- Personal duplicates update the existing attribute; work duplicates require the model to retrieve and merge the existing record.
- Updates use revision checks and preserve previous versions.
- All application writes go through `MemoryLifecycle`, which refreshes active summaries.
- No embeddings, vector database, external memory service, phrase triggers, or automatic conversation-extraction pass.

## Native model tool calling

The terminal chat sends one OpenAI-compatible tool definition to llama.cpp:

`memory — Store, update, and retrieve user memory.`

The model chooses whether to call it. PRIME validates the structured arguments, executes the operation through `MemoryLifecycle`, verifies writes against SQLite, and sends the result back as an OpenAI-compatible `tool` message. The model then generates its user-facing response.

Supported operations:

- `store`: create a personal or work memory.
- `update`: update an existing extended record using its ID and expected revision.
- `retrieve`: search active or extended memory.

There is deliberately no model-callable delete operation. The tool loop is capped at three rounds per user turn. Tool results are shown in the terminal when execution completes.

The system prompt contains PRIME's general behaviour only. Tool names, descriptions, and argument schemas are supplied through the API's `tools` field, not repeated in the prompt.

## Runtime

- `memory.py` — SQLite store and active-summary lifecycle.
- `prime.py` — conversation session, memory tool execution, and llama.cpp OpenAI-compatible adapter.
- `app.py` — interactive terminal interface.
- `tests/` — focused tests for storage, tool execution, SSE streaming, and tool-call round trips.
- `docs/memory-architecture.md` — memory design and lifecycle.

The adapter uses `POST /v1/chat/completions` and `GET /v1/models`. It supports streamed text and streamed tool-call argument fragments. It connects only to an already-running server, defaulting to `http://127.0.0.1:9931`.

## Run

From this folder in PowerShell, use the existing parent-level environment:

```powershell
..\venv\Scripts\python.exe .\app.py
```

Alternatively, create a V2-local environment:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\app.py
```

The default database is `data/prime_memory.db`. Optional environment variables: `PRIME_BASE_URL`, `PRIME_DB_PATH`, and `PRIME_API_KEY`.

Commands: `/help`, `/memory`, `/clear`, `/models`, `/quit`.

## Tests

```powershell
..\venv\Scripts\python.exe -m unittest discover -s tests -v
```

The core uses only the Python standard library.


## Skills

- skills/INDEX.md — eight skill IDs and one-line descriptions, always included in PRIME's system context.
- skill_runtime.py — read-only skill loader with load and read operations.
- load returns the selected skill's single SKILL.md operating manual and resource map.
- read lists one directory or returns one mapped text file.
- Skill choice is model-driven; there is no keyword router or forced loading for trivial requests.
- The V1 skill content was copied into V2 and consolidated. V1 remains unchanged.
- See docs/skills-architecture.md for the design and safety guarantees.


## Tools and MCP

- tools.py — one flat ToolExecutor for native and MCP-backed tools.
- llama.cpp receives all tool definitions directly through its OpenAI-compatible
  tools field and decides when to call them.
- The executor invokes the selected handler and returns its actual result or
  error to the model. There is no keyword router or separate agent planner.
- MCPManager launches explicitly configured local stdio MCP servers and
  registers their discovered tools in the same executor.
- MCP tools are namespaced as mcp__<server>__<tool>.
- MCP tools are approval-gated unless they explicitly declare
  annotations.readOnlyHint: true.
- Copy mcp_servers.example.json to mcp_servers.json to configure servers.
  Keep the real configuration local and do not commit credentials.
- /tools lists the capability definitions exposed to the model.

Current MCP transport support is local stdio. HTTP-based MCP transports are
not included yet. See docs/tools-and-mcp.md.


### Google integrations (V2)

V2 reuses the existing Gmail, Google Calendar and Google Drive API connector
implementations from V1, but registers their functions directly in the unified
V2 ToolExecutor. V1's registry, permission manager and MCP gateway are not
imported. GitHub is intentionally not included.

Google read/search operations are available directly to the model. Drafting or
sending email, creating calendar events, and creating/updating/trashing Drive
files require per-action approval. Email/file contents are not echoed during
approval prompts.

The OAuth client file remains at the existing project-level path:
capabilities/data/gmail/client_secret.json. OAuth tokens remain in Windows
Credential Manager under the existing separate Gmail, Calendar and Drive
service names. No credentials or token files are copied into V2.

Install V2 requirements, then run: python scripts/connect_google.py
The script authorizes Gmail, Calendar and Drive individually. Existing
Windows Credential Manager authorizations can be reused if their scopes remain valid.


## Workspace capabilities

PRIME exposes three workspace capabilities to the model:

- `workspace_read`: list directories, read UTF-8 text files, search files, and inspect file information.
- `workspace_write`: create files/directories, edit inclusive line ranges, exact text replacement, append, move, copy, and delete.
- `terminal_run`: run Windows PowerShell (default) or WSL commands.

File operations are confined to `workspace/`. Paths outside it require an explicit approval prompt. Every terminal command requires explicit approval. The terminal defaults to the workspace directory.


## Voice and interruption

- `voice.py` provides local microphone capture, Faster-Whisper transcription, and Piper speech output.
- `voice_mode.py` connects voice turns to the existing conversation session.
- Run `/voice` to enter hands-free mode; Ctrl+C returns to text mode.
- Speaking during generation closes the active llama.cpp stream; speaking during TTS stops playback.
- Set `PRIME_PIPER_MODEL` to the local `en_US-danny-low.onnx` model path.
- See `docs/voice-and-interruption.md` for setup, limitations, and hardware notes.
