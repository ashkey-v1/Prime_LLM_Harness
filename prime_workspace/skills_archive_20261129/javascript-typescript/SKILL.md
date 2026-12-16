---
name: javascript-typescript
description: "Write maintainable JavaScript and TypeScript with explicit types, modular design and predictable asynchronous behavior. Triggers on: Browser or server JavaScript, TypeScript projects, tooling and language-level debugging."
---

# JavaScript and TypeScript

Use the project's established runtime and strictness; validate inputs at boundaries; model asynchronous failures explicitly; test runtime behavior as well as types.

## When to activate

Browser or server JavaScript, TypeScript projects, tooling and language-level debugging.

## Operating procedure

1. Inspect the current project, environment and user constraints
2. Define inputs, outputs, interfaces and acceptance criteria
3. Choose the smallest suitable method and implement incrementally
4. Exercise normal, boundary and failure cases
5. Verify behavior and communicate evidence and limitations

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] The approach matches the actual task and environment
- [ ] Important edge cases and failure behavior are considered
- [ ] Existing user data and working behavior are preserved
- [ ] Results are verified and limitations are stated

## Common failure modes

- TypeScript types do not validate untrusted runtime data
- Avoid floating promises and implicit any
- Do not mix module systems casually.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
