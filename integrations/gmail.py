"""Small local Gmail API connector for PRIME.

OAuth tokens are stored in the OS credential store (Windows Credential Manager
through keyring). The OAuth client file belongs in capabilities/data/gmail/client_secret.json.
Email bodies are returned to PRIME's local model and are never logged here.
"""
import base64
import json
from email.message import EmailMessage
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
CLIENT_SECRET_FILE = PROJECT_DIR / "capabilities" / "data" / "gmail" / "client_secret.json"
KEYRING_SERVICE = "PRIME-Gmail"
KEYRING_USERNAME = "oauth-token"
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]


class GmailConnector:
    def __init__(self, client_secret_file=CLIENT_SECRET_FILE):
        self.client_secret_file = Path(client_secret_file)

    @staticmethod
    def _secure_keyring(keyring_module):
        backend = keyring_module.get_keyring()
        backend_name = (backend.__class__.__module__ + "." +
                        backend.__class__.__name__).lower()
        if "windows" not in backend_name:
            raise RuntimeError(
                "PRIME refused to store Gmail tokens: Windows Credential Manager "
                "is not the active keyring backend."
            )
        return keyring_module

    def _credentials(self):
        try:
            import keyring
            keyring = self._secure_keyring(keyring)
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
        except ImportError as exc:
            raise RuntimeError(
                "Gmail dependencies are missing. Install requirements.txt in PRIME's venv."
            ) from exc

        stored = keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)
        if not stored:
            raise RuntimeError(
                "Gmail is not connected. Add capabilities/data/gmail/client_secret.json and run "
                "python prime_workspace/integrations/scripts/connect_gmail.py."
            )
        info = json.loads(stored)
        credentials = Credentials.from_authorized_user_info(info, SCOPES)
        if credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            keyring.set_password(
                KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json()
            )
        if not credentials.valid:
            raise RuntimeError("Gmail authorization expired. Run prime_workspace/integrations/scripts/connect_gmail.py again.")
        return credentials

    def _service(self):
        try:
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise RuntimeError("Gmail API dependencies are not installed.") from exc
        return build("gmail", "v1", credentials=self._credentials(),
                     cache_discovery=False)

    def connect(self):
        """Run the one-time local OAuth consent flow; called only by setup script."""
        try:
            import keyring
            keyring = self._secure_keyring(keyring)
            from google_auth_oauthlib.flow import InstalledAppFlow
        except ImportError as exc:
            raise RuntimeError("Install PRIME's Gmail dependencies first.") from exc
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
        return {"connected": True, "credential_storage": "OS credential manager"}

    def status(self):
        credentials = self._credentials()
        service = self._service()
        profile = service.users().getProfile(userId="me").execute()
        return {
            "connected": True,
            "email_address": profile.get("emailAddress"),
            "messages_total": profile.get("messagesTotal"),
        }

    def search(self, query, max_results=10):
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Gmail search query cannot be empty.")
        max_results = max(1, min(int(max_results), 25))
        result = self._service().users().messages().list(
            userId="me", q=query.strip(), maxResults=max_results
        ).execute()
        messages = result.get("messages", [])
        return {
            "result_size_estimate": result.get("resultSizeEstimate", len(messages)),
            "messages": [
                {"id": item["id"], "thread_id": item.get("threadId")}
                for item in messages
            ],
        }

    @staticmethod
    def _decode_data(data):
        if not data:
            return ""
        padded = data + "=" * (-len(data) % 4)
        return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")

    @classmethod
    def _extract_body(cls, payload):
        mime_type = payload.get("mimeType", "")
        body = payload.get("body", {}).get("data")
        if body and mime_type in ("text/plain", "text/html"):
            return cls._decode_data(body)
        parts = payload.get("parts", [])
        for part in parts:
            if part.get("mimeType") == "text/plain":
                text = cls._extract_body(part)
                if text:
                    return text
        for part in parts:
            text = cls._extract_body(part)
            if text:
                return text
        return ""

    def read(self, message_id):
        if not isinstance(message_id, str) or not message_id.strip():
            raise ValueError("A Gmail message ID is required.")
        message = self._service().users().messages().get(
            userId="me", id=message_id.strip(), format="full"
        ).execute()
        headers = {
            item.get("name", "").lower(): item.get("value", "")
            for item in message.get("payload", {}).get("headers", [])
        }
        body = self._extract_body(message.get("payload", {}))
        return {
            "id": message.get("id"),
            "thread_id": message.get("threadId"),
            "from": headers.get("from", ""),
            "to": headers.get("to", ""),
            "cc": headers.get("cc", ""),
            "subject": headers.get("subject", ""),
            "date": headers.get("date", ""),
            "snippet": message.get("snippet", ""),
            "body": body[:30000],
            "body_truncated": len(body) > 30000,
        }

    def create_draft(self, to, subject, body, cc=""):
        if not to or not subject:
            raise ValueError("Recipient and subject are required to create a draft.")
        email = EmailMessage()
        email["To"] = to
        email["Subject"] = subject
        if cc:
            email["Cc"] = cc
        email.set_content(body or "")
        raw = base64.urlsafe_b64encode(email.as_bytes()).decode("ascii")
        draft = self._service().users().drafts().create(
            userId="me", body={"message": {"raw": raw}}
        ).execute()
        return {"draft_id": draft.get("id"), "message": "Draft created; not sent."}

    def send(self, to, subject, body, cc=""):
        if not to or not subject:
            raise ValueError("Recipient and subject are required to send email.")
        email = EmailMessage()
        email["To"] = to
        email["Subject"] = subject
        if cc:
            email["Cc"] = cc
        email.set_content(body or "")
        raw = base64.urlsafe_b64encode(email.as_bytes()).decode("ascii")
        sent = self._service().users().messages().send(
            userId="me", body={"raw": raw}
        ).execute()
        return {"message_id": sent.get("id"), "thread_id": sent.get("threadId"),
                "sent": True}
