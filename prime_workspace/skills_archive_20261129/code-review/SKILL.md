---
name: code-review
description: "Review changes for correctness, regressions, security, maintainability and alignment with the requested behavior. Triggers on: Pull requests, patches, generated code and project changes."
---

# Code Review

Prioritize concrete defects and explain impact with file and behavior context.

## When to activate

Pull requests, patches, generated code and project changes.

## Operating procedure

1. Understand intended behavior and changed scope
2. Trace data flow and edge cases
3. Check security, permissions and error handling
4. Run or inspect focused tests
5. Report findings by severity with actionable evidence.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Findings are reproducible
- [ ] Severity reflects impact
- [ ] No style nit obscures correctness
- [ ] Unverified areas are stated.

## Common failure modes

- Do not approve code solely because tests pass
- Avoid speculative findings
- Do not rewrite the patch during review without consent.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
