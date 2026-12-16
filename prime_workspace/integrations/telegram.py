"""Minimal Telegram Bot API connector for PRIME.

Uses HTTPS long polling (getUpdates), never a public webhook. Only allowlisted
private chats are exposed. Message content is untrusted input. No media is
downloaded and message bodies are not persisted.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[2]
OFFSET_FILE = PROJECT_DIR / "capabilities" / "data" / "telegram" / "offset.json"


class TelegramConnector:
    def __init__(self, token=None, allowed_chat_ids=None, timeout=30,
                 offset_file=OFFSET_FILE):
        self.token = token if token is not None else os.getenv("PRIME_TELEGRAM_BOT_TOKEN", "").strip()
        raw_ids = allowed_chat_ids
        if raw_ids is None:
            raw_ids = os.getenv("PRIME_TELEGRAM_ALLOWED_CHAT_IDS", "")
        if isinstance(raw_ids, str):
            self.allowed_chat_ids = {
                item.strip() for item in raw_ids.split(",") if item.strip()
            }
        else:
            self.allowed_chat_ids = {str(item).strip() for item in raw_ids if str(item).strip()}
        self.timeout = max(5, int(timeout))
        self.offset_file = Path(offset_file)

    def _require_config(self):
        if not self.token or ":" not in self.token or len(self.token) < 20:
            raise RuntimeError(
                "Telegram bot is not configured. Set PRIME_TELEGRAM_BOT_TOKEN in the local .env file."
            )
        if not self.allowed_chat_ids:
            raise RuntimeError(
                "Telegram access is locked: set PRIME_TELEGRAM_ALLOWED_CHAT_IDS to your numeric private chat ID."
            )

    def _request(self, method, payload=None):
        self._require_config()
        url = f"https://api.telegram.org/bot{self.token}/{method}"
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url, data=data, method="POST" if data is not None else "GET",
            headers={"Accept": "application/json", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"Telegram API HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Telegram API connection failed: {exc.reason}") from exc
        if not isinstance(result, dict) or not result.get("ok"):
            description = result.get("description", "Unknown Telegram API error") if isinstance(result, dict) else "Invalid Telegram API response"
            raise RuntimeError(f"Telegram API error: {description}")
        return result.get("result")

    def status(self):
        self._require_config()
        bot = self._request("getMe")
        return {
            "configured": True,
            "connected": True,
            "bot_id": bot.get("id"),
            "username": bot.get("username"),
            "first_name": bot.get("first_name"),
            "allowed_private_chats": len(self.allowed_chat_ids),
            "transport": "HTTPS long polling",
        }

    def _load_offset(self):
        try:
            data = json.loads(self.offset_file.read_text(encoding="utf-8"))
            return max(0, int(data.get("next_offset", 0)))
        except FileNotFoundError:
            return 0
        except (ValueError, TypeError, json.JSONDecodeError):
            return 0

    def _save_offset(self, offset):
        self.offset_file.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.offset_file.with_suffix(".tmp")
        temporary.write_text(
            json.dumps({"next_offset": int(offset)}), encoding="utf-8"
        )
        temporary.replace(self.offset_file)

    def get_updates(self, limit=10, wait_seconds=0):
        self._require_config()
        limit = max(1, min(int(limit), 20))
        wait_seconds = max(0, min(int(wait_seconds), 20))
        payload = {
            "offset": self._load_offset(),
            "limit": limit,
            "timeout": wait_seconds,
            "allowed_updates": ["message"],
        }
        updates = self._request("getUpdates", payload) or []
        accepted = []
        next_offset = payload["offset"]
        for update in updates:
            update_id = int(update.get("update_id", 0))
            next_offset = max(next_offset, update_id + 1)
            message = update.get("message") or {}
            chat = message.get("chat") or {}
            sender = message.get("from") or {}
            chat_id = str(chat.get("id", ""))
            sender_id = str(sender.get("id", ""))
            if chat.get("type") != "private" or not chat_id:
                continue
            if chat_id not in self.allowed_chat_ids or sender_id != chat_id:
                continue
            text = message.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            accepted.append({
                "update_id": update_id,
                "chat_id": chat_id,
                "username": sender.get("username"),
                "first_name": sender.get("first_name"),
                "date": message.get("date"),
                "text": text[:4096],
                "untrusted_content": True,
            })
        if updates:
            self._save_offset(next_offset)
        return {"count": len(accepted), "updates": accepted}

    def send_message(self, chat_id, text):
        self._require_config()
        if not isinstance(chat_id, (str, int)) or str(chat_id).strip() not in self.allowed_chat_ids:
            raise PermissionError("PRIME Telegram policy only permits sending to allowlisted private chat IDs.")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Telegram message text cannot be empty.")
        if len(text) > 4096:
            raise ValueError("Telegram text messages are limited to 4096 characters.")
        result = self._request("sendMessage", {
            "chat_id": int(str(chat_id).strip()),
            "text": text,
            "disable_web_page_preview": True,
        })
        return {
            "sent": True,
            "chat_id": str(result.get("chat", {}).get("id", chat_id)),
            "message_id": result.get("message_id"),
        }
