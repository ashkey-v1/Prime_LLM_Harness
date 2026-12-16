"""One-time Google Calendar OAuth setup for PRIME. Run from the project root."""
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[3]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from prime_workspace.integrations.calendar import GoogleCalendarConnector

if __name__ == "__main__":
    result = GoogleCalendarConnector().connect()
    print("Google Calendar connected. OAuth token stored in Windows Credential Manager.")
    print(result)
