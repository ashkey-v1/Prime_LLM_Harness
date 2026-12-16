---
name: i2c-debugging
description: "Diagnose I2C addressing, pull-ups, bus timing, stuck lines and multi-device conflicts. Triggers on: I2C sensor failures, address conflicts and intermittent peripheral communication."
---

# I2C Bus Debugging

Separate electrical bus faults from address and transaction mistakes.

## When to activate

I2C sensor failures, address conflicts and intermittent peripheral communication.

## Operating procedure

1. Verify supply, common ground and pull-up values
2. Scan addresses with safe bus settings
3. Check address pins and datasheet notation
4. Inspect clock/data waveforms
5. Recover stuck bus and retest each device alone.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Addresses are confirmed from datasheets
- [ ] Rise time and voltage are valid
- [ ] Bus recovery is tested
- [ ] Devices work individually and together.

## Common failure modes

- Do not blindly copy scanner results
- Avoid excessive pull-up strength
- Do not connect mixed voltage buses directly.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
