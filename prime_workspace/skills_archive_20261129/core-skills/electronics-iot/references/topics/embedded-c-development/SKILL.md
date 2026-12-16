---
name: embedded-c-development
description: "Develop resource-aware firmware with explicit memory, timing, peripheral and fault-handling constraints. Triggers on: Microcontroller firmware, peripheral drivers, interrupt handling and low-level embedded debugging."
---

# Embedded C Development

Write predictable firmware that respects hardware and real-time constraints.

## When to activate

Microcontroller firmware, peripheral drivers, interrupt handling and low-level embedded debugging.

## Operating procedure

1. Identify MCU, clock, toolchain, memory map and board constraints
2. Define peripheral ownership, pin mapping, timing and interrupt priorities
3. Use fixed-width types, explicit units and bounded buffers
4. Keep interrupt handlers short and defer noncritical work
5. Handle watchdogs, brownouts, timeouts and invalid sensor data.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Memory and buffer bounds are explicit
- [ ] Shared interrupt state is safe
- [ ] Timing assumptions are measured
- [ ] Fault behavior is defined.

## Common failure modes

- Avoid blocking delays in time-sensitive paths
- Volatile alone is not thread safety
- Never exceed electrical ratings.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
