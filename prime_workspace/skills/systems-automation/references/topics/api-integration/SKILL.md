# API and Application Integration

Integrate through documented interfaces with minimum scopes and transparent data flow.

## Workflow
1. Identify official API, account owner, data types, transfer direction and required operations.
2. Inspect API version, terms, rate limits, scopes and deprecation status.
3. Select least-privilege OAuth scopes; separate read, draft and send/write permissions.
4. Keep tokens in protected local storage; redact tokens, authorization headers and private payloads from logs.
5. Validate inputs and responses; handle pagination, rate limits, timeouts and transient errors.
6. Use idempotency keys or reconciliation before retrying side-effecting requests.
7. Preview outbound content and require approval before messages, purchases, posts or other external writes.
8. Test with a sandbox/test account; verify remote state and local data retention.

## Reliability and privacy
- TLS verification stays enabled. Validate redirect URIs, state/PKCE and issuer/audience where relevant.
- Local processing does not mean zero external transfer.
- Request minimum fields and retain data only as long as needed.
- Treat API responses and webhooks as untrusted input; verify webhook signatures and prevent replay/duplicate delivery.

## Quality gate
Scopes minimal; secrets protected; transfers disclosed; retries safe; write actions approved; remote postconditions verified.
