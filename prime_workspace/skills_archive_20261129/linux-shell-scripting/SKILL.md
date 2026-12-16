---
name: linux-shell-scripting
description: "Write robust Bash and POSIX shell scripts with safe quoting, error handling and portable assumptions. Triggers on: Linux automation, build scripts, file processing and service workflows."
---

# Linux Shell Scripting

Make shell scripts explicit about errors, paths and side effects.

## When to activate

Linux automation, build scripts, file processing and service workflows.

## Operating procedure

1. Choose Bash or POSIX shell intentionally
2. Quote variables and validate arguments
3. Use strict modes thoughtfully
4. Handle pipelines and temporary files safely
5. Test spaces, empty inputs and interruption.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Quoting prevents word splitting
- [ ] Temporary files are cleaned
- [ ] Exit codes propagate
- [ ] Destructive operations have dry-run or confirmation.

## Common failure modes

- Do not parse ls output
- Avoid eval
- Do not assume GNU-specific tools on every Unix system.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
