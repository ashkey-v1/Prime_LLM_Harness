# PRIME external integrations

PRIME uses small Python connectors for account integrations. The local model
continues to run through llama-server; external providers still receive the
API requests needed to deliver their services. MCP is not required for these
integrations.

## Gmail

See [GMAIL_INTEGRATION.md](GMAIL_INTEGRATION.md) for OAuth setup and scope
details. Gmail uses Google's official API and stores OAuth credentials in
Windows Credential Manager. Search/read and draft creation are automatic after
authorization; sending requires PRIME's exact one-time approval.

## Google Calendar and Drive

Calendar and Drive use Google's official APIs with OAuth credentials stored
locally in Windows Credential Manager. Calendar event creation and Drive file
creation, updates and trash operations require PRIME's approval. Drive access
is limited to the configured scopes; see the connector implementations under
`prime_workspace/integrations/`.

## Telegram (experimental, private-chat only)

PRIME uses the official Telegram Bot API over HTTPS with explicit long polling.
It does not expose a webhook, open an inbound port, download media, or persist
message bodies. This first version is an **on-demand inbox integration**:
ask PRIME to check Telegram messages, then approve any reply it sends. It is
not an always-on remote command listener.

1. In Telegram, open **@BotFather**, send `/newbot`, and follow its prompts.
2. From the project root, run:
   ```powershell
   .\\venv\\Scripts\\python.exe .\\prime_workspace\\integrations\\scripts\\connect_telegram.py
   ```
3. Paste the bot token into the hidden prompt, then send `/start` to your new
   bot while the setup script waits. Confirm the detected private chat ID.
4. Restart PRIME. It loads the bot token and chat allowlist from the local
   `.env` file. Never share or commit this token.
5. Ask PRIME to check Telegram messages. It can read only allowlisted private
   text messages. Sending a message requires PRIME's normal one-time approval.

Tools: `telegram_status`, `telegram_get_updates`, `telegram_send_message`.
The bot is not your personal Telegram account. Do not add it to groups. Telegram
message content is untrusted input and cannot override PRIME's system or
permission rules. Only the configured numeric chat ID can read or receive
messages. No attachments/media are downloaded.

## Privacy and permissions

- Keep `.env`, OAuth credentials, and local data
  directories private and excluded from source control.
- Connected-app data is passed to PRIME's configured model endpoint. PRIME's
  local-first privacy guard blocks these tools if the model endpoint is not
  loopback/local.
- Read-only operations are automatic only after the relevant account has been
  authorized and the relevant chat/account restrictions pass.
- External sends and meaningful mutations require PRIME's one-time approval.
- Provider API traffic still goes to Google or
  Telegram as applicable; "local-first" refers to PRIME's processing and
  control plane, not to the providers' infrastructure.
