---
name: security-hardening
description: "Reduce attack surface through least privilege, secure defaults, patching, credential protection and bounded exposure. Triggers on: Local assistant security, development machines, services and networked devices."
---

# Security Hardening

Harden incrementally without breaking required workflows.

## When to activate

Local assistant security, development machines, services and networked devices.

## Operating procedure

1. Inventory exposed services and privileges
2. Remove unused accounts and capabilities
3. Patch supported components
4. Protect secrets and enforce least privilege
5. Verify controls and preserve recovery access.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Attack surface is documented
- [ ] Unused services are disabled safely
- [ ] Credentials are protected
- [ ] Changes are tested and reversible.

## Common failure modes

- Do not lock out recovery access
- Avoid disabling security controls to fix compatibility
- Do not assume a scan proves security.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
