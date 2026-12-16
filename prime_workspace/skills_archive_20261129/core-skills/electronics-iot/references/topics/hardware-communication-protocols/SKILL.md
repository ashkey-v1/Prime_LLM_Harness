---
name: hardware-communication-protocols
description: "Design and debug UART, I2C and SPI communication using timing, addressing and electrical constraints. Triggers on: Microcontrollers, sensors, displays and modules exchanging data over wired serial buses."
---

# Hardware Communication Protocols

Verify the physical bus and protocol transaction before debugging application logic.

## When to activate

Microcontrollers, sensors, displays and modules exchanging data over wired serial buses.

## Operating procedure

1. Identify protocol, voltage, pins, clock and topology
2. Check ground, pull-ups, termination and wiring
3. Confirm address, mode, baud, polarity, phase and bit order
4. Capture transactions with logs or logic analyzer
5. Validate framing, acknowledgements, timeouts and recovery.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Electrical and timing constraints match datasheets
- [ ] Settings agree at both ends
- [ ] Errors and recovery are handled
- [ ] Waveforms or logs support diagnosis.

## Common failure modes

- Do not connect incompatible logic levels
- Do not assume an I2C address
- Verify signal integrity before raising bus speed.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
