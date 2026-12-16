# Gmail integration setup

PRIME's Gmail connector uses Google's official Gmail API. Email content is processed by PRIME's configured local model; it is not sent to a third-party AI service by this connector. Google still hosts the mailbox and receives API requests.

## One-time setup

1. In Google Cloud Console, create/select a project and enable the Gmail API.
2. Configure the OAuth consent screen for your account.
3. Create an OAuth client ID of type **Desktop app** and download its JSON file.
4. Create `capabilities/data/gmail/` in the PRIME project root and save the downloaded file as:
   `capabilities/data/gmail/client_secret.json`
5. From the project root, install the added dependencies:
   `venv\Scripts\python.exe -m pip install -r requirements.txt`
6. Connect the account:
   `venv\Scripts\python.exe prime_workspace\integrations\scripts\connect_gmail.py`
7. Complete Google's consent flow in the browser. The refresh/access token is stored in Windows Credential Manager via Python keyring, not in the project directory.
8. Restart PRIME and ask it to check Gmail connection status or search your inbox.

## Permissions and behaviour

- OAuth scopes: `gmail.readonly` and `gmail.compose`.
- Search and reading are automatic after account authorization.
- Creating a draft is allowed; it does not send the message.
- Sending requires PRIME's explicit per-action approval, with the exact recipient, subject and body shown before execution.
- No delete, archive, label modification, background polling, or cloud AI features are included in V1.
- The connector does not log email bodies.
- Google API/OAuth traffic is required to access Gmail. "Local" means PRIME's AI processing remains local; it does not mean Google cannot process the mailbox it hosts.

## Disconnect

Remove the stored token from Windows Credential Manager by deleting the credential named `PRIME-Gmail` / `oauth-token`, then remove `capabilities/data/gmail/client_secret.json`. You can also revoke PRIME's OAuth access from your Google Account security settings.
