# PRIME V2 — System Architecture

## 1. Purpose

PRIME V2 is a local-first assistant harness around llama.cpp. The language model interprets requests, decides when specialist instructions or tools are useful, selects capabilities, and writes responses. The Python application supplies execution, persistence, permissions, integrations, and interfaces.

There is no separate keyword router or independent agent planner in the intended request path.

## 2. High-level design

```mermaid
flowchart TD
    U[User] --> UI[Terminal or Voice Interface]
    UI --> S[Conversation Session]
    S <--> M[Memory Lifecycle]
    M <--> DB[(SQLite)]
    S <--> SK[Skill Runtime]
    SK <--> LIB[Read-only Skill Library]
    S <--> L[llama.cpp Adapter]
    L <--> SERVER[Existing llama.cpp Server]
    SERVER <--> MODEL[Local Language Model]
    S <--> TE[Unified ToolExecutor]
    TE --> N[Native Tools]
    TE --> MCP[Configured MCP stdio Servers]
    N --> W[Workspace file operations]
    N --> G[Gmail / Calendar / Drive]
```

## 3. Module responsibilities

| Module | Responsibility |
|---|---|
| `app.py` | Entry point, startup, terminal interface, command handling, shutdown |
| `prime.py` | Conversation/session behavior, model adapter, streaming, memory tool handling |
| `memory.py` | SQLite persistence, retrieval, revisions, active-memory lifecycle |
| `automatic_memory.py` | Local conversation journal and deferred important-memory consolidation |
| `skill_runtime.py` | Skill discovery and validated, read-only skill loading |
| `tools.py` | Unified tool execution and MCP management |
| `workspace_tools.py` | Workspace file operations |
| `integrations/google_tools.py` | Registers Google capabilities with the executor |
| `integrations/gmail.py` | Gmail connector |
| `integrations/calendar.py` | Calendar connector |
| `integrations/drive.py` | Drive connector |
| `voice.py` | Microphone capture, transcription, speech synthesis |
| `voice_mode.py` | Connects voice input/output to the conversation session |

## 4. Startup lifecycle

At startup, PRIME reads configuration, connects to the existing llama.cpp server, initializes memory, loads the skill catalogue, registers native capabilities, initializes configured MCP servers, creates the conversation session, and starts the interface.

The model server is external to the PRIME process. PRIME does not start, stop, install, or download models for it.

If the model endpoint is unreachable, the application should report the connection failure rather than claim the model is ready.

## 5. Conversation and tool lifecycle

```mermaid
sequenceDiagram
    participant User
    participant UI as Interface
    participant Session
    participant Model as llama.cpp
    participant Exec as ToolExecutor

    User->>UI: Submit message
    UI->>Session: Start user turn
    Session->>Model: Conversation + available tool schemas
    Model-->>Session: Stream response
    alt Tool call requested
        Model-->>Session: Tool name and arguments
        Session->>Exec: Validate and execute
        Exec-->>Session: Actual result or error
        Session->>Model: Tool result
        Model-->>Session: Continue and produce answer
    else No tool call
        Model-->>Session: Final response
    end
    Session-->>UI: Stream response
    UI-->>User: Display
```

The tool workflow is deliberately small:

1. **Discover:** available tool definitions are provided to the model.
2. **Execute:** PRIME validates and invokes the selected handler.
3. **Verify:** the handler's actual result or error is returned to the model.

A tool request is not proof of completion. The handler result determines whether the operation succeeded.

## 6. Model adapter

The adapter communicates with the OpenAI-compatible llama.cpp API:

- `GET /v1/models`
- `POST /v1/chat/completions`

It handles request construction, streamed server-sent events, text fragments, reasoning fragments when supplied by the server, fragmented tool-call arguments, tool-result round trips, errors, and cancellation.

The default base URL is `http://127.0.0.1:9931`. The model and server must support the tool-calling format expected by the application. PRIME cannot create reasoning content that the model/server does not emit.

## 7. Memory

Memory is stored in SQLite. It has two logical layers:

- **Active memory:** compact summaries intended to be loaded into the conversation context.
- **Extended memory:** detailed records retrieved on demand through memory operations.

The model-facing operations are `store`, `update`, and `retrieve`. Revision tracking preserves prior versions. There is no model-callable permanent-delete operation.

Completed turns are appended to a small SQLite journal after the response has finished. This capture performs no model inference. At shutdown, or on the next startup after an interrupted session, one bounded batch is reviewed by the existing local model; only durable, high-importance details are saved. Journal rows are deleted after successful consolidation. This work never runs in the active response-generation path.

Memory does not depend on vector embeddings or a vector database.

See [memory-architecture.md](memory-architecture.md).

## 8. Skills

The skill catalogue is kept compact. The model can load specialist instructions and skill-relative resources when useful. The runtime validates identifiers and confines reads to the selected skill directory. Skill files are read-only to the model-facing runtime.

Skills provide instructions and domain knowledge; they do not grant permissions or override the application's security boundaries.

See [skills-architecture.md](skills-architecture.md).

## 9. Tools and MCP

Native tools and MCP tools are exposed through the unified ToolExecutor. Native capabilities include memory, skills, workspace file operations, and Google services. Configured MCP servers add external capabilities.

Current MCP transport is local standard input/output (stdio). Tools are registered from configured servers and exposed using the MCP naming convention documented in [tools-and-mcp.md](tools-and-mcp.md). HTTP MCP transport is not implemented.

### REA gateway

The optional REA server is configured in the ignored local mcp_servers.json. Because REA advertises a large catalogue, PRIME can use gateway mode: the model sees only find_tools, get_tool_schema, and call_tool, while the manager retains the complete upstream catalogue behind those functions. The gateway retrieves the selected tool's actual schema on demand and preserves the upstream read-only annotations for PRIME's approval policy. See [reverse-engineer-anything.md](reverse-engineer-anything.md).

## 10. Workspace boundaries

Workspace file operations are constrained to the configured workspace. Requests targeting paths outside that boundary require explicit approval. Approval must not silently bypass the workspace boundary.

## 11. Google services

Gmail, Calendar, and Drive connectors register tools with the same executor. Read/search operations are distinct from operations that create external side effects. Side-effecting actions require explicit approval.

OAuth setup and credential handling are described in [setup.md](setup.md). GitHub integration is not part of this V2 scope.

## 12. Voice

Voice is an optional interface using microphone capture, speech recognition, and speech synthesis. It connects to the same conversation session rather than creating a separate assistant brain. Speaking during generation can interrupt the active stream; speech playback can also be interrupted.

See [voice-and-interruption.md](voice-and-interruption.md).

## 13. Security boundaries

- Skill access is read-only and confined to skill directories.
- Workspace file access is confined to the workspace unless an outside operation is explicitly approved.
- External side effects require approval.
- MCP servers must be explicitly configured and trusted.
- OAuth secrets, tokens, and private local configuration must remain outside source control.
- A successful operation must be based on the handler result, not on model narration.

## 14. Explicit exclusions and limitations

The current design does not include a separate agent planner, keyword-based tool routing, vector database/embedding memory, continuous or in-stream memory extraction, model-callable permanent memory deletion, HTTP MCP transport, unrestricted browser automation, GitHub integration, or llama.cpp lifecycle management. These are scope boundaries, not claims about future extensibility.

### Chrome browser

`browser_tools.py` registers a lazy, Chrome-backed browser capability through Playwright. It uses the installed Chrome executable and a dedicated PRIME profile, supports up to 3 tabs, and exposes search, open, read, click, tab management, and approval-gated downloads. PRIME must only browse when the user explicitly requests web research, current information, or a download.
