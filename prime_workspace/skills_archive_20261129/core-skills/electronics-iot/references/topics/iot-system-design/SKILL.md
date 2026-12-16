---
name: iot-system-design
description: "Design connected-device systems spanning sensors, firmware, connectivity, gateways, storage, dashboards and operations. Triggers on: End-to-end IoT prototypes and deployments involving devices, networks and data services."
---

# IoT System Design

Design the complete data path and failure behavior, not just the device demo.

## When to activate

End-to-end IoT prototypes and deployments involving devices, networks and data services.

## Operating procedure

1. Define sensing goals, sample rate, latency and environment
2. Choose device, power, connectivity and offline behavior
3. Specify message schema, identity and secure transport
4. Design ingestion, storage, visualization and retention
5. Test network loss, stale data, power interruption and device replacement.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] End-to-end data flow is explicit
- [ ] Device identity is protected
- [ ] Offline recovery is defined
- [ ] Power, cost and retention are considered.

## Common failure modes

- Do not assume cloud connectivity
- Avoid unnecessary raw data uploads
- Do not ship shared default credentials.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
