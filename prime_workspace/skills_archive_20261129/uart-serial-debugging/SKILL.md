---
name: uart-serial-debugging
description: "Configure and diagnose serial links, framing, baud rate, buffering and device console behavior. Triggers on: UART modules, serial sensors, debug consoles and boot logs."
---

# UART and Serial Debugging

Verify signal levels and framing before interpreting application payloads.

## When to activate

UART modules, serial sensors, debug consoles and boot logs.

## Operating procedure

1. Check TX/RX crossover and common ground
2. Confirm logic levels and baud rate
3. Match data bits, parity and stop bits
4. Inspect framing and buffer overruns
5. Test with loopback or known-good adapter.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Signal levels are compatible
- [ ] Framing matches
- [ ] Buffers handle expected bursts
- [ ] Logs do not expose credentials.

## Common failure modes

- Do not connect RS-232 directly to TTL UART
- Avoid floating RX lines
- Do not assume baud from device name.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
