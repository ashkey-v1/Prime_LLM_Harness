from pathlib import Path

root = Path(r"D:\\Recieve\\project_ava")

p = root / "docs" / "INTEGRATIONS_MCP.md"
s = p.read_text(encoding="utf-8")
marker = "MCP is not required for these integrations.\n"
status = """
## Integration status

| Integration | Status | Remaining step |
|---|---|---|
| Gmail | Connected | None |
| Google Calendar | Connected | None |
| Google Drive | Connected | None |
| Telegram | **Pending activation** | Create the bot with @BotFather, run `scripts/connect_telegram.py`, and verify a live message round-trip. |
| WhatsApp | **Pending activation** | Install Node.js dependencies, link the existing WhatsApp account by QR, and verify the local Baileys bridge. |

Telegram and WhatsApp are intentionally tracked as pending until account
pairing and a real end-to-end test are completed. Their code being present in
the project does not mean either service is currently connected or active.

"""
if "## Integration status" not in s:
    if marker not in s: raise SystemExit("Integration guide insertion point missing")
    s = s.replace(marker, marker + status, 1)
p.write_text(s, encoding="utf-8")

p = root / "docs" / "PRIME_ARCHITECTURE.md"
s = p.read_text(encoding="utf-8")
old = """### 7. External messaging integrations
- Gmail, Google Calendar and Google Drive use their official APIs.
- Experimental WhatsApp support uses a local loopback-only Baileys bridge.
- Experimental Telegram support uses the official Bot API over HTTPS long polling.
- Telegram is an on-demand private inbox integration, not an always-on remote command listener. It filters to explicitly allowlisted private chat IDs, ignores non-text/group updates, and does not download media or persist message bodies.
- Telegram reads/status checks are automatic after configuration; sending requires exact one-time approval.
- External messaging tools are blocked if the configured model endpoint is not local.
"""
new = """### 7. External messaging integrations
- Gmail, Google Calendar and Google Drive are connected and use their official APIs.
- WhatsApp is **pending activation**: the local loopback-only Baileys bridge and Python connector are present, but Node dependencies, QR pairing and a live end-to-end test remain.
- Telegram is **pending activation**: the official Bot API connector and tools are implemented and unit-tested, but the bot token/chat allowlist are not configured and a live message round-trip remains.
- Telegram is an on-demand private inbox, not an always-on remote command listener. It filters to explicitly allowlisted private chat IDs, ignores non-text/group updates, and does not download media or persist message bodies.
- Telegram reads/status checks are automatic after configuration; sending requires exact one-time approval.
- External messaging tools are blocked if the configured model endpoint is not local.
"""
if old in s:
    s = s.replace(old, new, 1)
elif "WhatsApp is **pending activation**" not in s:
    raise SystemExit("Architecture messaging section did not match expected text")
p.write_text(s, encoding="utf-8")

p = root / "README.md"
s = p.read_text(encoding="utf-8")
marker = "## Project layout\n"
status = """## Integration status

- Connected: Gmail, Google Calendar, Google Drive.
- Pending activation: Telegram and WhatsApp. Their code is present, but account
  setup/pairing and live end-to-end verification are still outstanding.
- Setup instructions and current status: [docs/INTEGRATIONS_MCP.md](docs/INTEGRATIONS_MCP.md).

"""
if "## Integration status" not in s:
    if marker not in s: raise SystemExit("README insertion point missing")
    s = s.replace(marker, status + marker, 1)
p.write_text(s, encoding="utf-8")
print("Updated README and integration/architecture status.")
