"""One-time local setup for PRIME's Telegram bot.

Run after creating a bot with @BotFather. The token is entered with hidden
input and saved only to the project's ignored .env file.
"""
import getpass
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = ROOT / ".env"
OFFSET_FILE = ROOT / "capabilities" / "data" / "telegram" / "offset.json"


def api(token, method, payload=None, timeout=70):
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, method="POST" if data is not None else "GET",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not result.get("ok"):
        raise RuntimeError(result.get("description", "Telegram API request failed"))
    return result["result"]


def set_env_value(text, key, value):
    lines = text.splitlines()
    prefix = key + "="
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            lines[index] = prefix + value
            break
    else:
        lines.append(prefix + value)
    return "\n".join(lines).rstrip() + "\n"


def main():
    print("PRIME Telegram setup")
    print("Create a bot with @BotFather, then paste its token below.")
    token = getpass.getpass("Bot token (input hidden): ").strip()
    if not token:
        print("No token entered; nothing changed.")
        return
    bot = api(token, "getMe")
    print(f"Validated bot: @{bot.get('username', 'unknown')}")
    print("Now open this bot in Telegram and send /start.")
    print("Waiting up to 60 seconds for your private chat message...")
    updates = api(token, "getUpdates", {
        "limit": 100, "timeout": 55, "allowed_updates": ["message"]
    }, timeout=65)
    candidates = {}
    highest = 0
    for update in updates:
        highest = max(highest, int(update.get("update_id", 0)) + 1)
        message = update.get("message") or {}
        chat = message.get("chat") or {}
        sender = message.get("from") or {}
        if chat.get("type") == "private" and str(chat.get("id")) == str(sender.get("id")):
            candidates[str(chat["id"])] = sender.get("username") or sender.get("first_name") or "private user"
    if not candidates:
        print("No private chat was received. Send /start to the bot and run this setup again.")
        return
    if len(candidates) == 1:
        chat_id, label = next(iter(candidates.items()))
        print(f"Detected private chat: {label} (ID {chat_id})")
    else:
        print("Private chats detected:")
        for chat_id, label in candidates.items():
            print(f"  {chat_id}: {label}")
        chat_id = input("Enter YOUR chat ID from this list: ").strip()
        if chat_id not in candidates:
            print("That ID was not detected; nothing changed.")
            return
    confirm = input(f"Allow PRIME to interact only with private chat {chat_id}? [y/N]: ").strip().lower()
    if confirm not in {"y", "yes"}:
        print("Setup cancelled; nothing changed.")
        return
    existing = ENV_FILE.read_text(encoding="utf-8") if ENV_FILE.exists() else ""
    updated = set_env_value(existing, "PRIME_TELEGRAM_BOT_TOKEN", token)
    updated = set_env_value(updated, "PRIME_TELEGRAM_ALLOWED_CHAT_IDS", chat_id)
    ENV_FILE.write_text(updated, encoding="utf-8")
    OFFSET_FILE.parent.mkdir(parents=True, exist_ok=True)
    OFFSET_FILE.write_text(json.dumps({"next_offset": highest}), encoding="utf-8")
    print("Telegram credentials and private-chat allowlist saved to the local .env.")
    print("Restart PRIME, then ask it to check Telegram messages.")


if __name__ == "__main__":
    main()
