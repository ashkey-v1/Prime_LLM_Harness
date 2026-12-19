# PRIME V2 — Installation and Setup

## 1. Requirements

Primary documented platform: Windows 10/11.

- Python 3.10 or newer; Python 3.11 64-bit recommended.
- PowerShell.
- An independently installed and running llama.cpp server.
- A model loaded by that server and an OpenAI-compatible API endpoint.
- Internet access during dependency installation.
- Optional: Google OAuth client configuration, MCP server commands, microphone/speaker hardware, Whisper and Piper model assets.

PRIME does not install, start, or configure llama.cpp.

## 2. Create an isolated environment

Open PowerShell in the PRIME V2 repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If script activation is blocked, use the interpreter directly without changing machine-wide execution policy:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Configure llama.cpp

Start the llama.cpp server separately. PRIME's default base URL is:

`http://127.0.0.1:9931`

Set a different URL for the current PowerShell session if needed:

```powershell
$env:PRIME_BASE_URL = "http://127.0.0.1:9931"
```

If the server requires an API key:

```powershell
$env:PRIME_API_KEY = "your-api-key"
```

Do not commit keys. PRIME expects the OpenAI-compatible endpoints `GET /v1/models` and `POST /v1/chat/completions`.

Check server reachability:

```powershell
Invoke-RestMethod http://127.0.0.1:9931/v1/models
```

The model server must be running and have a model loaded before PRIME can conduct a conversation.

## 4. Memory database

The default local database is:

`data/prime_memory.db`

It is initialized by the application. To override its location:

```powershell
$env:PRIME_DB_PATH = "D:\PRIME_DATA\prime_memory.db"
```

Keep database files out of Git. The `/clear` command clears the current conversation, not persistent memory.

## 5. MCP configuration

Create the local configuration from the example:

```powershell
Copy-Item .\mcp_servers.example.json .\mcp_servers.json
```

Edit `mcp_servers.json` to specify trusted server commands, arguments, environment, and working directory using the schema in the example file.

Current MCP support is for local stdio servers. HTTP transport is not implemented. Review every server command and environment variable before enabling it. Do not commit private configuration or secrets.

## 6. Google integrations

PRIME includes Gmail, Google Calendar, and Google Drive connectors.

The existing OAuth client file is expected at:

`capabilities/data/gmail/client_secret.json`

Supply this file locally; never commit it. The OAuth client must be configured for the required Google APIs and scopes.

Authorize all supported services:

```powershell
.\.venv\Scripts\python.exe .\scripts\connect_google.py
```

Or authorize one service:

```powershell
.\.venv\Scripts\python.exe .\scripts\connect_google.py gmail
.\.venv\Scripts\python.exe .\scripts\connect_google.py calendar
.\.venv\Scripts\python.exe .\scripts\connect_google.py drive
```

Tokens are stored through Windows Credential Manager. If authorization fails, check the OAuth client file, enabled APIs, requested scopes, consent configuration, and Credential Manager access.

Read/search operations are distinct from operations that cause external side effects. Sending messages, creating events, and modifying files require approval.

## 7. Voice configuration

Voice is optional and uses SoundDevice for audio, Faster-Whisper for transcription, and Piper TTS for synthesis.

The Piper ONNX model is supplied separately. Set its path:

```powershell
$env:PRIME_PIPER_MODEL = "D:\path\to\en_US-danny-low.onnx"
```

The matching Piper configuration JSON must accompany the ONNX model (normally the same filename with `.json` appended). The model assets are not bundled with the repository. Faster-Whisper may download its recognition model on first use.

Check microphone permissions and available input/output devices if voice initialization fails. Text mode should be tested independently of voice.

## 8. Launch

From the project root:

```powershell
.\.venv\Scripts\python.exe .\app.py
```

Startup connects to the configured model server, initializes memory and skills, registers native tools, attempts configured MCP connections, and starts the terminal interface. Optional integrations require their own configuration.

## 9. Terminal commands

| Command | Purpose |
|---|---|
| `/help` | Display available commands |
| `/memory` | Inspect memory |
| `/clear` | Clear conversation history |
| `/models` | List server models |
| `/tools` | List available tools |
| `/voice` | Enter voice mode |
| `/quit` | Exit PRIME |

## 10. Tests

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The suite covers local application components. A passing suite does not prove that a live model server, Google account, MCP process, microphone, or speaker is correctly configured. Verify those separately.

## 11. Troubleshooting

### Cannot connect to llama.cpp
Confirm the server is running, the URL and port are correct, a model is loaded, and `/v1/models` responds.

### No models listed
Inspect llama.cpp startup output and confirm the model loaded successfully.

### Google OAuth failure
Confirm the expected client-secret path, enabled APIs, consent configuration, scopes, and Windows Credential Manager state.

### MCP server unavailable
Check the configured command, arguments, working directory, environment variables, and that the server supports stdio MCP.

### Voice initialization failure
Check microphone permissions, audio devices, installed packages, Piper ONNX path, and matching JSON configuration.

### Test failure
Run tests from the project root using the V2 interpreter. Fix the first actionable traceback before interpreting later cascading failures.

## 12. Shutdown and data

Use `/quit` for normal shutdown. PRIME closes its managed resources; it does not stop the independent llama.cpp server.

Keep local runtime data, SQLite databases, workspace files, credentials, tokens, and private MCP configuration out of source control.
