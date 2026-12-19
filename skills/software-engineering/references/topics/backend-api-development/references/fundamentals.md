# Backend and API Fundamentals

## Contract design
Define resources and operations around domain meaning. Specify request/response schemas, identifiers, status/error semantics, pagination and compatibility expectations. Avoid leaking internal database models as accidental public contracts.

## Trust boundaries
Parse and validate input at the boundary. Authenticate the caller, then authorize the specific action and resource on the server. Client-side checks are usability only.

## Reliability
Set request and downstream timeouts. Bound concurrency, payload size and retries. Use idempotency keys or naturally idempotent operations before retrying state changes. Propagate cancellation when the caller no longer needs work.

## Separation
Keep transport concerns (HTTP parsing/status), domain rules and persistence concerns separable enough to test. Avoid unnecessary layers for a small service.

## Observability and privacy
Use structured logs and correlation identifiers. Never log tokens, passwords or full sensitive payloads. Return stable error codes/messages without stack traces or internal paths.

## Compatibility
Treat response fields, status codes, authentication and pagination as client-facing behavior. Version or migrate deliberately when breaking changes cannot be avoided.
