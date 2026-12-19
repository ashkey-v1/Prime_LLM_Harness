"""Authorize PRIME V2's Google services using the existing OAuth client.

Run with the V2 virtual environment. Existing V1 tokens in Windows Credential
Manager are reused when they have the required scopes; no token files are copied.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

V2_DIR = Path(__file__).resolve().parents[1]
if str(V2_DIR) not in sys.path:
    sys.path.insert(0, str(V2_DIR))

from integrations.gmail import GmailConnector
from integrations.calendar import GoogleCalendarConnector
from integrations.drive import GoogleDriveConnector


CONNECTORS = {
    "gmail": ("Gmail", GmailConnector),
    "calendar": ("Google Calendar", GoogleCalendarConnector),
    "drive": ("Google Drive", GoogleDriveConnector),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Connect PRIME V2 Google services.")
    parser.add_argument(
        "service", nargs="?", choices=["all", *CONNECTORS],
        default="all", help="Google service to authorize (default: all).",
    )
    service = parser.parse_args().service
    selected = list(CONNECTORS) if service == "all" else [service]
    for key in selected:
        label, connector_type = CONNECTORS[key]
        try:
            result = connector_type().connect()
            print(f"{label}: connected ({result.get('credential_storage', 'secure credential store')}).")
        except Exception as exc:
            print(f"{label}: connection failed: {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
