"""Google Drive connector for PRIME.

Read-only access can search and read the user's Drive. The drive.file scope
limits writes to files created/opened by this OAuth app. Mutations are exposed
only through PRIME's approval-gated tool registry, never through MCP.
"""
import io
import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
CLIENT_SECRET_FILE = PROJECT_DIR / "capabilities" / "data" / "gmail" / "client_secret.json"
KEYRING_SERVICE = "PRIME-Google-Drive"
KEYRING_USERNAME = "oauth-token"
SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/drive.file",
]
MAX_TEXT_BYTES = 2_000_000
SUPPORTED_TEXT_TYPES = {
    "text/plain", "text/markdown", "text/csv", "application/json",
    "text/html", "application/xml",
}


class GoogleDriveConnector:
    def __init__(self, client_secret_file=CLIENT_SECRET_FILE):
        self.client_secret_file = Path(client_secret_file)

    @staticmethod
    def _secure_keyring(keyring_module):
        backend = keyring_module.get_keyring()
        name = (backend.__class__.__module__ + "." + backend.__class__.__name__).lower()
        if "windows" not in name:
            raise RuntimeError("PRIME refused to store Drive tokens: Windows Credential Manager is not active.")
        return keyring_module

    def _credentials(self):
        try:
            import keyring
            keyring = self._secure_keyring(keyring)
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
        except ImportError as exc:
            raise RuntimeError("Google Drive dependencies are missing.") from exc
        stored = keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)
        if not stored:
            raise RuntimeError("Google Drive is not connected. Run prime_workspace/integrations/scripts/connect_drive.py.")
        credentials = Credentials.from_authorized_user_info(json.loads(stored), SCOPES)
        if credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            keyring.set_password(KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json())
        if not credentials.valid or not credentials.has_scopes(SCOPES):
            raise RuntimeError("Google Drive authorization is incomplete or expired. Run prime_workspace/integrations/scripts/connect_drive.py again.")
        return credentials

    def _service(self):
        try:
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise RuntimeError("Google Drive API dependencies are not installed.") from exc
        return build("drive", "v3", credentials=self._credentials(), cache_discovery=False)

    def connect(self):
        try:
            import keyring
            keyring = self._secure_keyring(keyring)
            from google_auth_oauthlib.flow import InstalledAppFlow
        except ImportError as exc:
            raise RuntimeError("Install PRIME's Google API dependencies first.") from exc
        if not self.client_secret_file.is_file():
            raise FileNotFoundError(f"Google OAuth client file not found: {self.client_secret_file}")
        flow = InstalledAppFlow.from_client_secrets_file(str(self.client_secret_file), SCOPES)
        credentials = flow.run_local_server(port=0, open_browser=True)
        keyring.set_password(KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json())
        return {"connected": True, "credential_storage": "Windows Credential Manager"}

    def status(self):
        about = self._service().about().get(fields="user(displayName,emailAddress),storageQuota").execute()
        user, quota = about.get("user", {}), about.get("storageQuota", {})
        return {
            "connected": True,
            "display_name": user.get("displayName"),
            "email_address": user.get("emailAddress"),
            "storage_usage_bytes": quota.get("usage"),
            "storage_limit_bytes": quota.get("limit"),
        }

    def search(self, query, max_results=10):
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Google Drive search query cannot be empty.")
        query = query.strip().replace("\\", "\\\\").replace("'", "\\'")
        max_results = max(1, min(int(max_results), 25))
        response = self._service().files().list(
            q=f"trashed = false and (name contains '{query}' or fullText contains '{query}')",
            pageSize=max_results, orderBy="modifiedTime desc",
            fields="files(id,name,mimeType,size,modifiedTime,webViewLink,parents)",
        ).execute()
        files = response.get("files", [])
        return {"count": len(files), "files": files}

    def read(self, file_id):
        if not isinstance(file_id, str) or not file_id.strip():
            raise ValueError("A Google Drive file ID is required.")
        service = self._service()
        file_id = file_id.strip()
        metadata = service.files().get(
            fileId=file_id, fields="id,name,mimeType,size,modifiedTime,webViewLink"
        ).execute()
        mime = metadata.get("mimeType", "")
        if mime == "application/vnd.google-apps.folder":
            raise ValueError("A folder cannot be read as a document.")
        if mime == "application/vnd.google-apps.document":
            data = service.files().export(fileId=file_id, mimeType="text/plain").execute()
        elif mime == "application/vnd.google-apps.spreadsheet":
            data = service.files().export(fileId=file_id, mimeType="text/csv").execute()
        elif mime.startswith("application/vnd.google-apps."):
            raise ValueError(
                "This Google Workspace file type cannot be exported as plain text by this connector. "
                "Google Docs and Sheets are supported; binary exports are not loaded into PRIME context."
            )
        elif mime in SUPPORTED_TEXT_TYPES:
            data = service.files().get_media(fileId=file_id).execute()
        else:
            raise ValueError(f"Unsupported text preview type: {mime or 'unknown'}. Binary files are not loaded into PRIME context.")
        body = data if isinstance(data, str) else data.decode("utf-8", errors="replace")
        encoded = body.encode("utf-8")
        truncated = len(encoded) > MAX_TEXT_BYTES
        if truncated:
            body = encoded[:MAX_TEXT_BYTES].decode("utf-8", errors="ignore")
        return {
            "file": metadata, "content": body, "truncated": truncated,
            "content_limit_bytes": MAX_TEXT_BYTES, "untrusted_content": True,
        }

    def create_text_file(self, name, content, mime_type="text/plain", folder_id=""):
        if not isinstance(name, str) or not name.strip() or not isinstance(content, str):
            raise ValueError("A file name and text content are required.")
        if mime_type not in SUPPORTED_TEXT_TYPES:
            raise ValueError("Unsupported text MIME type.")
        if len(content.encode("utf-8")) > MAX_TEXT_BYTES:
            raise ValueError("File content exceeds the 2 MB safety limit.")
        from googleapiclient.http import MediaIoBaseUpload
        metadata = {"name": name.strip(), "mimeType": mime_type}
        if folder_id:
            metadata["parents"] = [folder_id]
        media = MediaIoBaseUpload(io.BytesIO(content.encode("utf-8")), mimetype=mime_type, resumable=False)
        created = self._service().files().create(
            body=metadata, media_body=media, fields="id,name,mimeType,webViewLink"
        ).execute()
        return {"created": True, "file": created}

    def update_text_file(self, file_id, content, mime_type="text/plain"):
        if not isinstance(file_id, str) or not file_id.strip() or not isinstance(content, str):
            raise ValueError("A file ID and text content are required.")
        if mime_type not in SUPPORTED_TEXT_TYPES:
            raise ValueError("Unsupported text MIME type.")
        if len(content.encode("utf-8")) > MAX_TEXT_BYTES:
            raise ValueError("File content exceeds the 2 MB safety limit.")
        from googleapiclient.http import MediaIoBaseUpload
        media = MediaIoBaseUpload(io.BytesIO(content.encode("utf-8")), mimetype=mime_type, resumable=False)
        updated = self._service().files().update(
            fileId=file_id.strip(), media_body=media,
            fields="id,name,mimeType,webViewLink,modifiedTime",
        ).execute()
        return {"updated": True, "file": updated}

    def trash_file(self, file_id):
        if not isinstance(file_id, str) or not file_id.strip():
            raise ValueError("A Google Drive file ID is required.")
        result = self._service().files().update(
            fileId=file_id.strip(), body={"trashed": True}, fields="id,name,trashed"
        ).execute()
        return {"trashed": True, "file": result}
