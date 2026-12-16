"""One-time Gmail OAuth setup for PRIME. Run from the project root."""
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[3]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from prime_workspace.integrations.gmail import GmailConnector

if __name__ == "__main__":
    result = GmailConnector().connect()
    print("Gmail connected. OAuth token stored in Windows Credential Manager.")
    print(result)
