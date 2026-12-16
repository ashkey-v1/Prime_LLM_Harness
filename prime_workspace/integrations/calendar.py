"""Google Calendar connector for PRIME.

Uses a separate OAuth grant and Windows Credential Manager entry. Calendar
content is returned to PRIME's local runtime and is never logged here.
"""
import json
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
CLIENT_SECRET_FILE = PROJECT_DIR / "capabilities" / "data" / "gmail" / "client_secret.json"
KEYRING_SERVICE = "PRIME-Google-Calendar"
KEYRING_USERNAME = "oauth-token"
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


class GoogleCalendarConnector:
    def __init__(self, client_secret_file=CLIENT_SECRET_FILE):
        self.client_secret_file = Path(client_secret_file)

    @staticmethod
    def _secure_keyring(keyring_module):
        backend = keyring_module.get_keyring()
        backend_name = (backend.__class__.__module__ + "." +
                        backend.__class__.__name__).lower()
        if "windows" not in backend_name:
            raise RuntimeError(
                "PRIME refused to store Calendar tokens: Windows Credential "
                "Manager is not the active keyring backend."
            )
        return keyring_module

    def _credentials(self):
        try:
            import keyring
            keyring = self._secure_keyring(keyring)
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
        except ImportError as exc:
            raise RuntimeError("Google Calendar dependencies are missing.") from exc

        stored = keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)
        if not stored:
            raise RuntimeError(
                "Google Calendar is not connected. Run "
                "python prime_workspace/integrations/scripts/connect_calendar.py."
            )
        info = json.loads(stored)
        credentials = Credentials.from_authorized_user_info(info, SCOPES)
        if credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            keyring.set_password(
                KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json()
            )
        if not credentials.valid or not credentials.has_scopes(SCOPES):
            raise RuntimeError(
                "Google Calendar authorization is incomplete or expired. "
                "Run prime_workspace/integrations/scripts/connect_calendar.py again."
            )
        return credentials

    def _service(self):
        try:
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise RuntimeError("Google Calendar API dependencies are not installed.") from exc
        return build("calendar", "v3", credentials=self._credentials(),
                     cache_discovery=False)

    def connect(self):
        try:
            import keyring
            keyring = self._secure_keyring(keyring)
            from google_auth_oauthlib.flow import InstalledAppFlow
        except ImportError as exc:
            raise RuntimeError("Install PRIME's Google API dependencies first.") from exc
        if not self.client_secret_file.is_file():
            raise FileNotFoundError(
                f"Google OAuth client file not found: {self.client_secret_file}"
            )
        flow = InstalledAppFlow.from_client_secrets_file(
            str(self.client_secret_file), SCOPES
        )
        credentials = flow.run_local_server(port=0, open_browser=True)
        keyring.set_password(
            KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json()
        )
        return {"connected": True, "credential_storage": "Windows Credential Manager"}

    def status(self):
        calendar = self._service().calendars().get(calendarId="primary").execute()
        return {
            "connected": True,
            "calendar_id": calendar.get("id"),
            "calendar_name": calendar.get("summary"),
            "time_zone": calendar.get("timeZone"),
        }

    def list_events(self, time_min, time_max, max_results=10):
        start = self._parse_datetime(time_min, "time_min")
        end = self._parse_datetime(time_max, "time_max")
        if end <= start:
            raise ValueError("time_max must be later than time_min.")
        max_results = max(1, min(int(max_results), 25))
        result = self._service().events().list(
            calendarId="primary",
            timeMin=start.isoformat(),
            timeMax=end.isoformat(),
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
        ).execute()
        events = []
        for item in result.get("items", []):
            events.append({
                "id": item.get("id"),
                "summary": item.get("summary", "(no title)"),
                "description": (item.get("description") or "")[:2000],
                "location": item.get("location", ""),
                "start": item.get("start", {}),
                "end": item.get("end", {}),
                "status": item.get("status", ""),
                "html_link": item.get("htmlLink", ""),
            })
        return {"count": len(events), "events": events}

    def create_event(self, summary, start, end, description="", location="",
                     time_zone=""):
        if not isinstance(summary, str) or not summary.strip():
            raise ValueError("Event summary cannot be empty.")
        start_dt = self._parse_datetime(start, "start")
        end_dt = self._parse_datetime(end, "end")
        if end_dt <= start_dt:
            raise ValueError("Event end must be later than its start.")
        event = {
            "summary": summary.strip(),
            "start": {"dateTime": start_dt.isoformat()},
            "end": {"dateTime": end_dt.isoformat()},
        }
        if description:
            event["description"] = description[:8000]
        if location:
            event["location"] = location[:1000]
        if time_zone:
            event["start"]["timeZone"] = time_zone
            event["end"]["timeZone"] = time_zone
        created = self._service().events().insert(
            calendarId="primary", body=event
        ).execute()
        return {
            "created": True,
            "event_id": created.get("id"),
            "summary": created.get("summary"),
            "html_link": created.get("htmlLink", ""),
            "start": created.get("start", {}),
            "end": created.get("end", {}),
        }

    @staticmethod
    def _parse_datetime(value, field):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be an ISO-8601 datetime with a timezone.")
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"{field} must be a valid ISO-8601 datetime.") from exc
        if parsed.tzinfo is None:
            raise ValueError(f"{field} must include a timezone offset.")
        return parsed
