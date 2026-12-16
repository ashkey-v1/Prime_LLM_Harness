---
name: testing-quality
description: "Design layered tests and verification plans that expose regressions, boundary failures and integration defects. Triggers on: Implementing changes, validating features, diagnosing regressions or preparing releases."
---

# Testing and Quality Engineering

Match test effort to risk and provide reproducible evidence.

## When to activate

Implementing changes, validating features, diagnosing regressions or preparing releases.

## Operating procedure

1. Identify critical behaviors, invariants and failure modes
2. Select unit, integration, system or manual tests appropriate to risk
3. Cover normal paths, boundaries, invalid input, permissions and recovery
4. Use deterministic fixtures and isolate external services
5. Run targeted tests then broader suites and report scope accurately.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Tests assert behavior
- [ ] Important edge cases and permissions are covered
- [ ] Failures are not hidden
- [ ] Results identify command and scope.

## Common failure modes

- Do not write tests that merely repeat implementation
- Test count is not a quality metric
- Do not claim full verification from a narrow run.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
