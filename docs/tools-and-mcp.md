# PRIME V2 Tools and MCP

## Design

llama.cpp remains the model-facing tool-calling interface. It receives the
function definitions, produces tool calls, and receives tool results as
OpenAI-compatible `tool` messages.

`tools.py` is the small execution bridge:

- `ToolExecutor` keeps one flat list of function definitions and handlers.
- Native capabilities register a definition and Python handler.
- `MCPManager` starts explicitly configured local MCP stdio servers, discovers
  their tools, and registers them in the same executor.
- Tool results and failures are returned to the model; the harness does not
  choose tools based on keywords or user phrasing.

## Three-stage flow

1. Discover: PRIME receives the available tool schemas through llama.cpp.
2. Execute: the executor invokes the selected native or MCP handler.
3. Verify: the result or error is returned to PRIME, which forms the response.

## Built-in web research

The read-only web_search and web_fetch tools are registered as native
capabilities with the same ToolExecutor. The model chooses when to research,
which queries to run, and which result pages to fetch. Searches and selected
page fetches can run concurrently; results are bounded and cached. Search
snippets are discovery leads, not verified evidence.

External research is opt-in. The model is instructed to stop when the evidence
is sufficient and cite the pages it actually inspected. See
[web-research.md](web-research.md) for limits, provider details, and safety
behavior.

## MCP configuration

Copy `mcp_servers.example.json` to `mcp_servers.json` and configure only
servers you trust. The real configuration is local and should not be committed.
Each enabled server needs a command and optional string-list `args`, string-map
`env`, and `cwd`.

Current transport support: local MCP stdio servers. HTTP-based MCP transports
are not implemented in this first version.

Tools declaring `annotations.readOnlyHint: true` can run without an approval
prompt. Other MCP tools require explicit user approval by default. A missing
approval callback always denies those calls. Native memory and skill tools keep
their existing operation-specific validation and behavior.

The MCP process is started by PRIME and closed when PRIME exits. PRIME does not
start, stop, or configure the llama.cpp server.

## Terminal

- `/tools` lists the actual tool definitions available to the model.
- MCP tools are namespaced as `mcp__<server>__<tool>` to avoid name collisions.
- An unavailable or invalid MCP server is reported without preventing PRIME
  from starting; other configured servers can still connect.

On Windows, if an MCP server is distributed as an npm `.cmd` command, configure
its launcher through `cmd` with `/c` and the server command in the argument list.


## Google services

Gmail, Google Calendar and Google Drive are registered as native V2 tools
through integrations/google_tools.py. They use the same ToolExecutor as
other native and MCP tools; they do not run through a second MCP server or the
V1 registry. GitHub is intentionally excluded.

Their connector implementations live in integrations/. OAuth client
configuration remains in the existing project-level
capabilities/data/gmail/client_secret.json; tokens remain in Windows Credential
Manager. Run scripts/connect_google.py with the V2 environment to authorize
each service. Writes and external side effects require approval.
