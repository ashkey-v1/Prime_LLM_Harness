---
name: raspberry-pi-development
description: "Build reliable Raspberry Pi applications involving Linux, GPIO, peripherals, services and edge workloads. Triggers on: Raspberry Pi boards, GPIO projects, local gateways and edge computing."
---

# Raspberry Pi Development

Account for Linux scheduling, GPIO voltage and storage reliability.

## When to activate

Raspberry Pi boards, GPIO projects, local gateways and edge computing.

## Operating procedure

1. Identify Pi model, OS and interface needs
2. Check GPIO 3.3V limits and peripheral wiring
3. Choose maintained libraries and service model
4. Protect SD storage and configure startup
5. Test power loss, boot and sustained load.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] GPIO voltage limits are respected
- [ ] Service recovers after reboot
- [ ] Storage writes are bounded
- [ ] Thermal and power limits are checked.

## Common failure modes

- Do not apply 5V to GPIO
- Avoid unsafe power interruption
- Do not rely on unstable SD cards for heavy writes.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
