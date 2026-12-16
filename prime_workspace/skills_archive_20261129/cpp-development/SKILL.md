---
name: cpp-development
description: "Build and maintain modern C++ programs with attention to ownership, lifetime, performance and compiler portability. Triggers on: C++ applications, native extensions, embedded-adjacent code, performance work and build failures."
---

# C++ Development

Prefer clear ownership and correctness before micro-optimization.

## When to activate

C++ applications, native extensions, embedded-adjacent code, performance work and build failures.

## Operating procedure

1. Inspect compiler, language standard, build system and target platforms
2. Define ownership, object lifetime, error behavior and API boundaries
3. Prefer RAII, standard containers, algorithms and smart pointers
4. Build with useful warnings and add tests or sanitizers
5. Profile before optimizing and document platform assumptions.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Resources are released deterministically
- [ ] Pointers and references do not outlive objects
- [ ] Build standard and flags are explicit
- [ ] Warnings and tests are investigated.

## Common failure modes

- Avoid raw owning pointers without a reason
- Do not optimize without measurement
- Do not assume portability across compilers.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
