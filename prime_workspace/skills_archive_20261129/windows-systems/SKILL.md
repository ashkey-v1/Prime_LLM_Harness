---
name: windows-systems
description: "Diagnose Windows development environments, PowerShell, processes, paths, services and configuration safely. Triggers on: Windows setup, PowerShell automation, environment variables, process issues and developer tooling."
---

# Windows Systems

Use native, reversible workflows and protect system configuration.

## When to activate

Windows setup, PowerShell automation, environment variables, process issues and developer tooling.

## Operating procedure

1. Identify Windows version, shell and project environment
2. Inspect paths, process state, services, logs and variables
3. Prefer scoped PowerShell commands and project-local configuration
4. Back up files before modifications
5. Verify results in a fresh process or terminal.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Commands match actual shell
- [ ] Project venv and system Python are not confused
- [ ] Changes are scoped and reversible
- [ ] Prohibited system changes are not attempted.

## Common failure modes

- Do not mix CMD and PowerShell syntax
- Prefer process-scoped policy changes
- Avoid administrator terminals without need.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
