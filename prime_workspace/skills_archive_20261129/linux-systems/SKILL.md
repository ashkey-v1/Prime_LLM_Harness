---
name: linux-systems
description: "Operate and troubleshoot Linux environments, processes, filesystems, services, packages and permissions safely. Triggers on: Linux administration, shell workflows, service diagnostics and development environments."
---

# Linux Systems

Inspect first, make reversible changes and protect system integrity.

## When to activate

Linux administration, shell workflows, service diagnostics and development environments.

## Operating procedure

1. Identify distribution, kernel, privileges, filesystem and service manager
2. Inspect processes, logs, disk, memory, network and configuration
3. Prefer documented package managers and allowlisted commands
4. Back up configuration and validate syntax before restart
5. Use least privilege and verify service health.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Commands match detected distribution and shell
- [ ] System changes are approved
- [ ] Backups exist before risky edits
- [ ] Service status and logs confirm results.

## Common failure modes

- Do not run unreviewed remote scripts as root
- Avoid destructive wildcards
- Do not assume systemd or a package manager.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
