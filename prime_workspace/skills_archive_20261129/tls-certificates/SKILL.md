---
name: tls-certificates
description: "Diagnose HTTPS trust, certificate chains, hostname matching, expiry and secure client configuration. Triggers on: HTTPS failures, OAuth integrations, local TLS services and certificate renewal."
---

# TLS and Certificate Operations

Fix trust and identity issues without weakening validation.

## When to activate

HTTPS failures, OAuth integrations, local TLS services and certificate renewal.

## Operating procedure

1. Inspect hostname, certificate chain and expiry
2. Check trust store and intermediate certificates
3. Verify SAN and hostname matching
4. Renew or configure correct chain
5. Test clients with validation enabled.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Hostname and chain validate
- [ ] Private keys remain protected
- [ ] Renewal is monitored
- [ ] Client validation stays enabled.

## Common failure modes

- Do not disable certificate verification
- Never share private keys
- Do not trust a certificate solely because it is self-signed.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
