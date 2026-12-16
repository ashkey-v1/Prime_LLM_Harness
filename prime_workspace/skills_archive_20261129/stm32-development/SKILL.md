---
name: stm32-development
description: "Develop STM32 firmware with HAL or LL, clocks, timers, DMA, interrupts and peripheral configuration. Triggers on: STM32 microcontrollers, CubeIDE, CubeMX and low-level firmware."
---

# STM32 Development

Treat clock tree, pin mux and interrupt behavior as first-class design constraints.

## When to activate

STM32 microcontrollers, CubeIDE, CubeMX and low-level firmware.

## Operating procedure

1. Identify MCU family and board
2. Verify clock tree and pin alternate functions
3. Configure peripheral and DMA ownership
4. Build and flash a minimal test
5. Measure timing and validate error recovery.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Clock assumptions are correct
- [ ] Pin mux is verified
- [ ] DMA buffers and cache behavior are safe
- [ ] Build and flashing are reproducible.

## Common failure modes

- Do not assume HAL behavior across families
- Avoid blocking inside interrupts
- Verify clock frequencies rather than copying defaults.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
