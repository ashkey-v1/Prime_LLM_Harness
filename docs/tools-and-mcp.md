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

## MCP configuration

Copy `mcp_servers.example.json` to `mcp_servers.json` and configure only
servers you trust. The real configuration is local and should not be committed.
Each enabled server needs a command and optional string-list `args`, string-map
`env`, and `cwd`.
Relative working directories are resolved from the MCP configuration file's
directory, not the terminal's current directory. The tracked example configures
the REA server and can be copied directly on Windows; `mcp_servers.json` remains ignored by Git.

Current transport support: local MCP stdio servers. HTTP-based MCP transports
are not implemented in this first version.

REA exposes its large catalogue through only three model-facing gateway
functions: `find_tools`, `get_tool_schema`, and `call_tool`. PRIME discovers
one specialist operation at a time and retrieves its exact schema only when
needed. Tools declaring `annotations.readOnlyHint: true` can run without an
approval prompt. Other MCP tools require explicit user approval by default.
A missing approval callback always denies those calls. Native memory and skill
tools keep their existing operation-specific validation and behavior.

The MCP process is started by PRIME and closed when PRIME exits. PRIME does not
start, stop, or configure the llama.cpp server.

## Available tools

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

## Chrome browser

PRIME exposes a native Chrome browser capability only when the user explicitly requests web research, current information, or a download. The backend uses the installed Google Chrome executable through Playwright; it does not download a second Chromium browser. A dedicated profile is stored in the ignored `workspace/.browser_profile/` directory, and Chrome starts lazily on first browser use.

- `browser_search(query, max_results?)`: Bing web search in Chrome, or Bing News when news=true; 3 results by default, hard maximum 5. Latest-news requests use news=true and should open/read selected articles.
- `browser_open(url, new_tab?)`: navigate to a public HTTP(S) page.
- `browser_read(tab?)`: read up to 16,000 characters and return up to 25 numbered links.
- `browser_click(link_index, tab?, new_tab?)`: follow a numbered link from the last page read in that tab.
- `browser_tabs()`: list open tabs.
- `browser_close_tab(tab)`: close a tab.
- `browser_download(url, filename?)`: save a file under `workspace/downloads/`; requires approval, is limited to 25 MB, and blocks common executable/script extensions.

The browser is limited to 3 active tabs. Local/private/reserved IP destinations are blocked for navigations and intercepted network requests. Browsing is not automatic; the system prompt requires an explicit user request.
