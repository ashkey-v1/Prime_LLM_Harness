---
name: power-electronics
description: "Design and review power conversion, regulation, switching, protection and thermal behavior safely. Triggers on: Regulators, battery-powered systems, converters and power distribution."
---

# Power Electronics Fundamentals

Respect energy, transient and thermal limits and verify with appropriate instruments.

## When to activate

Regulators, battery-powered systems, converters and power distribution.

## Operating procedure

1. Define input range, load and transient profile
2. Choose topology and components from ratings
3. Design protection, filtering and thermal path
4. Review layout and switching-current loops
5. Test with current limits and measure ripple and temperature.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Voltage and current margins are adequate
- [ ] Thermal limits are met
- [ ] Protection is present
- [ ] Measurements cover startup and load transients.

## Common failure modes

- Do not probe live high-voltage circuits without proper training
- Avoid undersized components
- Observe battery safety.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
