---
name: spi-peripheral-design
description: "Integrate SPI sensors, displays, flash and converters with correct modes, chip-select timing and bus sharing. Triggers on: SPI-connected devices and high-speed peripheral debugging."
---

# SPI Peripheral Design

Treat mode, chip select and timing as part of each device contract.

## When to activate

SPI-connected devices and high-speed peripheral debugging.

## Operating procedure

1. Read device timing diagrams
2. Set CPOL, CPHA, bit order and clock
3. Manage chip select and bus ownership
4. Validate command and response framing
5. Test shared bus devices at conservative speed.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Each device uses correct mode
- [ ] Chip-select timing meets datasheet
- [ ] Bus sharing is deterministic
- [ ] Signal integrity is verified.

## Common failure modes

- Do not assume all SPI devices share one mode
- Avoid overlapping chip selects
- Do not exceed device clock ratings.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
