---
name: command-line-scripting
description: "Create safe, repeatable command-line tools with clear arguments, exit codes, logs and dry-run support. Triggers on: CLI utilities, batch processing and repeatable developer tasks."
---

# Command-Line Scripting

Make scripts predictable, bounded and safe to rerun.

## When to activate

CLI utilities, batch processing and repeatable developer tasks.

## Operating procedure

1. Define arguments, defaults and exit behavior
2. Validate paths and inputs
3. Support dry-run for mutations
4. Handle errors and interruption
5. Test quoting, spaces and unusual filenames.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Exit codes are meaningful
- [ ] Destructive steps have safeguards
- [ ] Paths are validated
- [ ] Logs do not expose secrets.

## Common failure modes

- Avoid broad wildcards
- Do not assume current working directory
- Do not swallow failures.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
