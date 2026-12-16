---
name: mqtt-messaging
description: "Design MQTT topics, QoS, retained messages, sessions and broker security for reliable device messaging. Triggers on: IoT telemetry, command channels and broker integration."
---

# MQTT Messaging

Design topic ownership and message semantics before connecting devices.

## When to activate

IoT telemetry, command channels and broker integration.

## Operating procedure

1. Define topic hierarchy and payload schema
2. Choose QoS and retained behavior intentionally
3. Configure client identity and TLS
4. Handle reconnect and offline queues
5. Test duplicate delivery and stale retained state.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Topics have clear ownership
- [ ] Commands are authorized
- [ ] QoS matches delivery needs
- [ ] Retained messages cannot mislead clients.

## Common failure modes

- Do not publish secrets in topics
- QoS does not guarantee exactly-once business effects
- Avoid wildcard subscriptions without need.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
