"""Launch PRIME's shared integrations MCP server over stdio."""
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[3]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from prime_workspace.integrations.mcp_server import main

if __name__ == "__main__":
    main()
