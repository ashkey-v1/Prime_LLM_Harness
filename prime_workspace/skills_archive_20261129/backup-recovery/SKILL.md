---
name: backup-recovery
description: "Design and verify backups, restoration procedures and recovery objectives for files, databases and services. Triggers on: Important project data, databases, device configuration and system recovery planning."
---

# Backup and Recovery

A backup is only useful when restoration has been tested.

## When to activate

Important project data, databases, device configuration and system recovery planning.

## Operating procedure

1. Identify critical data and acceptable loss window
2. Choose backup frequency and retention
3. Protect backup encryption and access
4. Test restoration to an isolated target
5. Document recovery order and verification.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Restore test succeeds
- [ ] Backup copies are protected
- [ ] Retention is explicit
- [ ] Recovery objectives are realistic.

## Common failure modes

- Do not treat sync as backup
- Avoid keeping the only backup beside the source
- Never overwrite the source during restore testing.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
