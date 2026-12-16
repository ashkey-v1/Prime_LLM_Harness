---
name: api-integration
description: "Connect services through documented APIs with secure authentication, minimal data exchange and resilient request handling. Triggers on: Gmail or other app connections, OAuth, REST APIs, webhooks and local adapters."
---

# API and Application Integration

Minimize data exposure and make permissions and side effects explicit.

## When to activate

Gmail or other app connections, OAuth, REST APIs, webhooks and local adapters.

## Operating procedure

1. Confirm official API, scopes and data flow
2. Request narrow OAuth scopes and protect local tokens
3. Define what leaves the machine and what is retained
4. Use TLS, timeouts, pagination and bounded retries
5. Separate read, draft and send capabilities with approval gates.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Scopes are least privilege
- [ ] Secrets never enter prompts or logs
- [ ] External transfers are disclosed
- [ ] Write actions require approval.

## Common failure modes

- Do not scrape private content instead of official APIs
- Local processing does not mean zero external transfer
- Avoid broad scopes.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
