---
name: test-automation
description: "Automate repeatable test execution, fixtures, reporting and CI checks without making tests flaky. Triggers on: Regression suites, continuous integration and browser or API automation."
---

# Test Automation

Make automated tests deterministic, focused and maintainable.

## When to activate

Regression suites, continuous integration and browser or API automation.

## Operating procedure

1. Identify critical user journeys
2. Choose unit, API or browser automation layer
3. Build isolated fixtures and stable selectors
4. Capture useful failure artifacts
5. Run in clean environments and track flaky tests.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Tests are repeatable
- [ ] Fixtures are isolated
- [ ] Failures provide diagnostic evidence
- [ ] Flaky tests are fixed rather than hidden.

## Common failure modes

- Avoid arbitrary sleeps
- Do not depend on test order
- Do not retry failures until they appear green.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
