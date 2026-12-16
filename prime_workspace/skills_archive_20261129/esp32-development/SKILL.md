---
name: esp32-development
description: "Build ESP32 firmware using appropriate SDKs, GPIO, peripherals, Wi-Fi, Bluetooth and power-management features. Triggers on: ESP32 boards, sensor projects, wireless devices and firmware troubleshooting."
---

# ESP32 Development

Select the correct ESP32 variant and stack, then validate actual board constraints.

## When to activate

ESP32 boards, sensor projects, wireless devices and firmware troubleshooting.

## Operating procedure

1. Identify chip, board revision, flash and framework
2. Check pin capabilities, boot pins, voltage and peripheral conflicts
3. Create minimal build and verify flashing and serial logs
4. Add peripherals and networking incrementally with timeouts
5. Test disconnects, reboot, brownout and sustained operation.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Board and chip variant are correct
- [ ] Pin assignments respect constraints
- [ ] Credentials are not committed
- [ ] Reconnect and recovery paths are tested.

## Common failure modes

- ESP32 variants do not share all pins or radios
- Avoid blocking network calls in critical loops
- Do not expose device credentials.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
