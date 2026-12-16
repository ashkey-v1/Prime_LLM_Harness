---
name: web-security
description: "Identify and reduce common web risks across input handling, sessions, authorization, browser security and dependencies. Triggers on: Web application reviews, API security and secure frontend/backend implementation."
---

# Web Application Security

Treat every trust boundary explicitly and follow least privilege.

## When to activate

Web application reviews, API security and secure frontend/backend implementation.

## Operating procedure

1. Map assets, users and trust boundaries
2. Validate and encode data by context
3. Enforce server-side authorization and secure sessions
4. Apply CSRF, CSP and transport protections as appropriate
5. Test abuse cases and dependency exposure.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Authorization is checked server-side
- [ ] Secrets and tokens are protected
- [ ] Output encoding matches context
- [ ] Security tests cover relevant threats.

## Common failure modes

- Do not rely on client-side checks
- Avoid custom cryptography
- Do not expose stack traces or secrets.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
