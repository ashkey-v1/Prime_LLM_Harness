---
name: motor-control
description: "Select and control motors, drivers and actuators with safe power stages, feedback and control loops. Triggers on: DC motors, servos, steppers, fans, pumps and robotics prototypes."
---

# Motor Control and Actuation

Design around current, voltage, heat and mechanical load, not only control code.

## When to activate

DC motors, servos, steppers, fans, pumps and robotics prototypes.

## Operating procedure

1. Identify motor type and stall current
2. Select rated driver and protection
3. Plan supply, grounding and thermal paths
4. Implement safe startup, limits and feedback
5. Test under representative load and fault conditions.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Driver and supply handle peak current
- [ ] Protection and emergency stop are considered
- [ ] Thermal behavior is measured
- [ ] Mechanical hazards are controlled.

## Common failure modes

- Do not drive motors directly from MCU pins
- Do not size supply from no-load current
- Keep hands clear during tests.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
