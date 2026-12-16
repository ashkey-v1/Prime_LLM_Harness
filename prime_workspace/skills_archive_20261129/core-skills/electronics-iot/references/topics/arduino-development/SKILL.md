---
name: arduino-development
description: "Build Arduino-compatible firmware using libraries, GPIO, timers, serial interfaces and board-specific constraints. Triggers on: Arduino boards, rapid prototypes and sensor or actuator projects."
---

# Arduino Development

Use the correct board core and validate library and pin compatibility.

## When to activate

Arduino boards, rapid prototypes and sensor or actuator projects.

## Operating procedure

1. Identify exact board and core
2. Check pin capabilities and voltage
3. Create a minimal compile and serial test
4. Add libraries and peripherals incrementally
5. Test reset, timing and power behavior.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Board core and libraries are pinned or recorded
- [ ] Pins are compatible
- [ ] Memory limits are respected
- [ ] Hardware behavior is verified.

## Common failure modes

- Do not assume every Arduino board is 5V
- Avoid delay in time-sensitive loops
- Check library compatibility.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
