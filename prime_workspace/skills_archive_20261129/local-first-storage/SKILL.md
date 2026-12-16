---
name: local-first-storage
description: "Design local data persistence, synchronization and backup behavior with privacy and offline use in mind. Triggers on: Private assistant memory, local documents, offline applications and device data."
---

# Local-First Data Storage

Keep user data local by default and make synchronization explicit.

## When to activate

Private assistant memory, local documents, offline applications and device data.

## Operating procedure

1. Classify data sensitivity and ownership
2. Choose local storage format and encryption needs
3. Define schema, migrations and retention
4. Plan export, backup and recovery
5. If sync exists, specify conflict resolution and remote data flow.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Data location is clear
- [ ] Sensitive data is protected
- [ ] Migrations are recoverable
- [ ] Sync behavior is disclosed.

## Common failure modes

- Do not silently upload local data
- Do not confuse encryption at rest with access control
- Avoid irreversible retention policies.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
