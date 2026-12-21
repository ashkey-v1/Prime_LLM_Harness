# PRIME V2

PRIME is a local-first, model-driven personal assistant built around an independently running llama.cpp server. The model is responsible for understanding requests and choosing capabilities; the Python harness provides memory, skills, tools, integrations, permissions, and the user interface.

V2 is an independent implementation. It does not depend on the V1 runtime.

## Principles

- **The model is the brain:** no separate keyword-based agent planner.
- **Local-first:** conversation handling, memory, skills, and local execution run on the user's machine.
- **One tool execution path:** native and MCP tools use a unified executor.
- **Progressive skills:** specialist instructions are loaded when needed.
- **Explicit permissions:** sensitive operations and external side effects require approval.
- **Verified outcomes:** PRIME should report success only when the handler confirms it.
- **Independent model server:** PRIME connects to llama.cpp; it does not install, configure, or manage the server.

## Architecture

```text
User
 |
 v
Terminal interface / Voice interface
 |
 v
Conversation session <------> Memory (SQLite)
 |                 |
 |                 +--------> Skills runtime (read-only skill library)
 |
 +----> llama.cpp adapter <----> Existing llama.cpp server <----> Local model
 |
 +----> Unified ToolExecutor
          |-- Native tools
          |    |-- Memory
          |    |-- Skills
          |    |-- Workspace file operations
          |    |-- Gmail / Calendar / Drive
          |
          +-- Configured local MCP stdio servers
```

See [docs/architecture.md](docs/architecture.md) for module responsibilities and request lifecycle.

## Project structure

```text
prime_v2/
├── app.py
├── prime.py
├── memory.py
├── automatic_memory.py
├── skill_runtime.py
├── tools.py
├── workspace_tools.py
├── voice.py
├── voice_mode.py
├── integrations/
│   ├── gmail.py
│   ├── calendar.py
│   ├── drive.py
│   └── google_tools.py
├── scripts/
│   └── connect_google.py
├── skills/
│   └── INDEX.md
├── tests/
├── docs/
├── data/                 # local runtime data; do not commit
├── workspace/            # local workspace; do not commit contents
├── mcp_servers.example.json
├── requirements.txt
└── README.md
```

## Quick start (Windows PowerShell)

Requirements: Windows 10/11, Python 3.10+ (Python 3.11 64-bit recommended), and an independently running llama.cpp server exposing its OpenAI-compatible API.

From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
$env:PRIME_BASE_URL = "http://127.0.0.1:9931"
python .\app.py
```

If PowerShell activation is restricted, use the environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\app.py
```

Detailed instructions, configuration, integrations, and troubleshooting: [docs/setup.md](docs/setup.md).

## llama.cpp connection

Default endpoint: `http://127.0.0.1:9931`

PRIME uses:
- `GET /v1/models`
- `POST /v1/chat/completions`

Optional environment variables:
- `PRIME_BASE_URL`: server base URL.
- `PRIME_API_KEY`: API key if required by the server.
- `PRIME_DB_PATH`: override the SQLite database path.
- `PRIME_PIPER_MODEL`: path to a local Piper ONNX voice model.

PRIME does not download models or manage llama.cpp server lifecycle.

## Core capabilities

### Memory
SQLite-backed active and extended memory, plus quiet automatic chat capture. Completed turns are journaled locally without an extra model call; important details are consolidated at shutdown or recovered at the next startup. Temporary journal entries are deleted after successful consolidation. See [docs/memory-architecture.md](docs/memory-architecture.md).

### Skills
A compact skill index is available at startup; specialist instructions and resources are loaded on demand. See [docs/skills-architecture.md](docs/skills-architecture.md).

### Tools and MCP
Native and configured MCP tools share the ToolExecutor. Current MCP transport is local stdio. See [docs/tools-and-mcp.md](docs/tools-and-mcp.md).

### Workspace
Workspace file inspection and editing are provided through workspace tools. File operations are constrained by the workspace boundary.

### Google
Gmail, Calendar, and Drive integrations are included and require local OAuth setup. See [docs/setup.md](docs/setup.md).

### Chrome browser

PRIME uses the installed Google Chrome through Playwright, with a dedicated profile under `workspace/.browser_profile/`. Chrome starts only when browsing is first requested. It supports Bing web/news search, navigation, page reading, link following, tab management, and approval-gated downloads. It is limited to 3 active tabs and returns at most 5 search results (3 by default). No separate Chromium download is required.

### Reverse engineering (REA)

PRIME includes the REA specialist skill for investigating shipped applications,
binaries, packages, firmware and recorded runtime evidence. It uses the official
REA MCP backend through a compact three-tool gateway, so the full REA catalogue
does not inflate every model request.

On Windows, ensure Node.js/npm are installed, then copy
`mcp_servers.example.json` to `mcp_servers.json` in the project root. PRIME
starts the pinned REA server on launch. Ask PRIME to use REA to inspect a
specific authorized target; it will load the skill, discover the appropriate
REA operation, retrieve its schema and request approval for operations that
are not explicitly marked read-only. Optional native analysis engines such as
Ghidra, Hopper or IDA are not installed automatically.

See [docs/reverse-engineer-anything.md](docs/reverse-engineer-anything.md).

## Documentation map

- [Architecture](docs/architecture.md)
- [Installation and setup](docs/setup.md)
- [Memory](docs/memory-architecture.md)
- [Skills](docs/skills-architecture.md)
- [Tools and MCP](docs/tools-and-mcp.md)
- [Voice and interruption](docs/voice-and-interruption.md)
