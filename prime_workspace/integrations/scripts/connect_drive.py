"""Authorize PRIME's Google Drive connector."""
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_DIR))

from prime_workspace.integrations.drive import GoogleDriveConnector

if __name__ == "__main__":
    print(GoogleDriveConnector().connect())
