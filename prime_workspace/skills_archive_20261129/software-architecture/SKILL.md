---
name: software-architecture
description: "Shape modular software boundaries, interfaces and evolution paths while respecting existing constraints and complexity budgets. Triggers on: New system design, refactoring plans, integration boundaries and reliability reviews."
---

# Software Architecture

Choose the smallest architecture that meets requirements and leaves sensible extension points.

## When to activate

New system design, refactoring plans, integration boundaries and reliability reviews.

## Operating procedure

1. Identify responsibilities, users, runtime boundaries and constraints
2. Map existing modules and data flows before proposing changes
3. Define interfaces, ownership, failure boundaries and configuration
4. Compare alternatives using complexity, reliability, privacy and maintainability
5. Plan incremental migration with compatibility, rollback and decision notes.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Every component has a clear responsibility
- [ ] Dependencies flow in an understandable direction
- [ ] Failure and recovery are considered
- [ ] No infrastructure is added without a concrete need.

## Common failure modes

- Do not split every function into a module
- Do not rewrite working code to match a diagram
- Avoid speculative extensibility.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
