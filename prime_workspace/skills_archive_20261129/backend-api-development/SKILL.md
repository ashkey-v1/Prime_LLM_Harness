---
name: backend-api-development
description: "Design reliable server-side services and APIs with explicit contracts, validation, authentication and failure handling. Triggers on: REST or RPC APIs, local services, web backends, service integration and endpoint debugging."
---

# Backend and API Development

Make contracts predictable and protect data at trust boundaries.

## When to activate

REST or RPC APIs, local services, web backends, service integration and endpoint debugging.

## Operating procedure

1. Define resources, operations, schemas and error semantics
2. Validate inputs and authorize sensitive operations at boundaries
3. Separate business logic from transport and persistence
4. Set timeouts, bounded retries, idempotency and rate limits
5. Test success, invalid input, authorization and downstream failure.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] API contracts are documented
- [ ] Authentication and authorization are distinct
- [ ] Errors do not leak internals
- [ ] Retries cannot duplicate actions.

## Common failure modes

- Never trust client-side validation alone
- Do not log tokens or private payloads
- Avoid unbounded retries.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
