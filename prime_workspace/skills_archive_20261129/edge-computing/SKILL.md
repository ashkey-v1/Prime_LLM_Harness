---
name: edge-computing
description: "Place data processing and inference near devices while balancing latency, bandwidth, power and maintainability. Triggers on: Local gateways, offline inference and industrial or IoT edge deployments."
---

# Edge Computing

Keep critical local behavior independent of unreliable upstream services.

## When to activate

Local gateways, offline inference and industrial or IoT edge deployments.

## Operating procedure

1. Define latency and offline requirements
2. Choose hardware and runtime
3. Partition local and remote responsibilities
4. Plan updates, observability and data buffering
5. Benchmark under thermal and power limits.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Offline functions are explicit
- [ ] Data synchronization is recoverable
- [ ] Resource use is measured
- [ ] Updates can roll back.

## Common failure modes

- Do not assume edge devices have stable connectivity
- Avoid heavyweight stacks on constrained hardware
- Protect cached private data.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
