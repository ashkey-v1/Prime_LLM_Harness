# Agent and Tool Design Fundamentals

## Trust boundary
Treat model-generated arguments, user-provided files, retrieved text and tool results as untrusted. The model proposes; host code validates and authorizes.

## Tool contracts
Use narrow names and schemas with explicit types, required fields, ranges, defaults and structured errors. Separate read, write and external side-effect operations.

## Authorization
Enforce workspace scope, allowlists, approvals and policy in host code on every call. Never infer approval from model text or previous unrelated actions.

## Reliability
Set timeouts, output limits, concurrency caps and cancellation. Make writes idempotent or use deduplication keys. Return enough information to verify postconditions.

## Audit and tests
Record sanitized arguments, actor/session, approval, target, result and correlation ID. Test malformed inputs, path traversal, injection, repeated calls, denial, timeout and partial failure.
