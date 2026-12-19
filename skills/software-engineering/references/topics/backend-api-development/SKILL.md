---
name: backend-api-development
description: Design and implement reliable server-side APIs with explicit contracts, validation, authorization, idempotency and failure handling.
---

# Backend and API Development

Make service contracts predictable and protect data at trust boundaries. Treat API behavior as a contract used by clients, not merely a route handler.

## Workflow
1. Identify consumers, resources, operations, data sensitivity and compatibility constraints.
2. Define request/response schemas, status/error semantics, pagination, filtering and versioning needs.
3. Validate untrusted input at the boundary; authenticate identity and authorize every protected action server-side.
4. Separate transport parsing, domain logic and persistence enough to test each without unnecessary layers.
5. Define timeouts, cancellation, bounded retries, idempotency and rate limits according to operation semantics.
6. Avoid leaking stack traces, secrets or private payloads. Log correlation/context safely.
7. Test success, malformed input, missing resources, unauthenticated/unauthorized access, duplicate requests and downstream failures.
8. Reopen changed files, run relevant checks and exercise the API contract using safe test data.

## Contract principles
- Use stable resource identifiers and consistent naming.
- Make errors machine-readable and useful without exposing internals.
- Distinguish authentication from authorization.
- Retries are safe only when operations are idempotent or protected by idempotency keys.
- Bound request size, concurrency, execution time and response payloads.
- Keep secrets server-side; never rely on client validation for security.

## Boundary
Use Database Design for schema, SQL and migration decisions. Use Systems & Automation for deployment, reverse proxy, TLS and service operations. Use Web UI for browser-facing client experience.

## Selective references
- `references/fundamentals.md` — contracts and service boundaries.
