"""Central policy for files and directories PRIME must never expose to the model.

This is intentionally conservative: credential/session directories are blocked as
whole subtrees, not merely by a short list of known filenames.
"""
from pathlib import Path

SENSITIVE_DIR_NAMES = {
    ".aws", ".ssh", ".credentials", ".secrets",
    "auth", "auth_info", 
     ".wwebjs_auth", "sessions", "session",
    "tokens", "token", "credentials", "secrets",
}

SENSITIVE_EXACT_NAMES = {
    ".env", ".env.local", ".env.development", ".env.production",
    "credentials.json", "creds.json", "secrets.json",
    "token.json", "tokens.json", "token.pickle", "oauth_token.json", "google_token.json", "client_secret.json",
    "id_rsa", "id_ed25519", "identity", "identity.key",
    "identity-key", "signed-pre-key",
}

SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".keystore"}
SENSITIVE_PREFIXES = (
    "app-state-sync-key-", "sender-key-", "pre-key-",
    "session-", "sender-key-memory-", "device-list-",
)


def is_sensitive_path(path):
    """Return True when any path component identifies credential/session material."""
    parts = Path(path).parts
    for raw_part in parts:
        name = raw_part.casefold()
        if name in SENSITIVE_DIR_NAMES or name in SENSITIVE_EXACT_NAMES:
            return True
        if name.startswith(".env.") or name.startswith(SENSITIVE_PREFIXES):
            return True
        if Path(name).suffix.casefold() in SENSITIVE_SUFFIXES:
            return True
    return False
