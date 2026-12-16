---
name: hardware-testing
description: "Plan bench tests for electrical behavior, interfaces, environmental limits and failure recovery. Triggers on: Prototype validation, board bring-up and IoT device verification."
---

# Hardware Testing and Validation

Turn assumptions into measurable tests with safe limits.

## When to activate

Prototype validation, board bring-up and IoT device verification.

## Operating procedure

1. Define test objectives and acceptance limits
2. Inspect board before power
3. Use current-limited supply and staged bring-up
4. Measure rails, signals and thermal behavior
5. Record failures and retest after corrections.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Power-up is staged
- [ ] Measurements have units and conditions
- [ ] Limits and pass criteria are explicit
- [ ] Test evidence is retained.

## Common failure modes

- Do not power unknown boards at full current
- Avoid probing without ground reference
- Do not declare reliability from a brief smoke test.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
