---
name: nodejs-development
description: "Build Node.js services and tooling with safe asynchronous I/O, package discipline and runtime observability. Triggers on: Node.js APIs, CLI tools, scripts and backend services."
---

# Node.js Development

Use asynchronous APIs carefully and keep dependencies minimal.

## When to activate

Node.js APIs, CLI tools, scripts and backend services.

## Operating procedure

1. Inspect Node version and package manager
2. Define CLI or service contracts
3. Handle streams, errors and cancellation
4. Pin and audit dependencies
5. Test process exit and failure behavior.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Unhandled rejections are handled
- [ ] Inputs and paths are validated
- [ ] Dependencies are justified
- [ ] Process shutdown is predictable.

## Common failure modes

- Do not block the event loop
- Avoid shell interpolation with untrusted input
- Do not commit secrets.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
