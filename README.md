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
          |    |-- Workspace / terminal
          |    |-- Gmail / Calendar / Drive
          |    |-- Web search / page fetch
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
SQLite-backed active and extended memory. The model-facing memory operations are store, update, and retrieve. See [docs/memory-architecture.md](docs/memory-architecture.md).

### Skills
A compact skill index is available at startup; specialist instructions and resources are loaded on demand. See [docs/skills-architecture.md](docs/skills-architecture.md).

### Tools and MCP
Native and configured MCP tools share the ToolExecutor. Current MCP transport is local stdio. See [docs/tools-and-mcp.md](docs/tools-and-mcp.md).

### Web research
PRIME has read-only web search and selective page extraction. The model chooses when to research, which queries to run, and which pages to inspect; Python handles parallel requests, bounded extraction, caching, and URL safety checks. External research remains opt-in. See [docs/web-research.md](docs/web-research.md).

### Workspace
Workspace read/write and terminal capabilities are provided through workspace tools. File operations are constrained by the workspace boundary; terminal execution requires approval.

### Google
Gmail, Calendar, and Drive integrations are included and require local OAuth setup. See [docs/setup.md](docs/setup.md).

### Voice
Optional microphone, transcription, and speech synthesis pipeline. Voice requires local model assets and audio hardware. See [docs/voice-and-interruption.md](docs/voice-and-interruption.md).

## Terminal commands

| Command | Purpose |
|---|---|
| `/help` | Show available commands |
| `/memory` | Inspect memory |
| `/clear` | Clear current conversation history (not saved memory) |
| `/models` | List server models |
| `/tools` | List available tools |
| `/voice` | Enter voice mode |
| `/quit` | Exit PRIME |

## Tests

Run from the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Automated tests do not replace live verification of llama.cpp, OAuth accounts, MCP servers, microphones, or speakers.

## Security and Git hygiene

Do not commit:
- `.venv/`, `venv/`, Python caches.
- Local SQLite databases or other runtime data.
- Local workspace contents.
- `.env` files, OAuth secrets, access tokens, or private `mcp_servers.json`.

Review `git status` and staged filenames before every commit.

## Current limitations

- llama.cpp must be installed, configured, and started separately.
- MCP currently uses local stdio transport; HTTP transport is not implemented.
- Web search uses Bing's public HTML results and lightweight page extraction; it is not a full browser and some sites may block automated access. See [docs/web-research.md](docs/web-research.md).
- Google features require valid OAuth configuration and authorization.
- Voice requires separately supplied model assets and compatible audio hardware.
- Memory uses SQLite, not embeddings or a vector database; there is no automatic conversation-wide extraction pipeline.
- GitHub integration is not included.
- A passing test suite does not establish that every external service is configured in a particular environment.

## Documentation map

- [Architecture](docs/architecture.md)
- [Installation and setup](docs/setup.md)
- [Memory](docs/memory-architecture.md)
- [Skills](docs/skills-architecture.md)
- [Tools and MCP](docs/tools-and-mcp.md)
- [Web research](docs/web-research.md)
- [Voice and interruption](docs/voice-and-interruption.md)
