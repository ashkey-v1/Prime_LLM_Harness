---
name: performance-benchmarking
description: "Design repeatable benchmarks for latency, throughput, memory, power and quality under representative workloads. Triggers on: Model inference, applications, hardware and optimization decisions."
---

# Performance Benchmarking

Measure comparable workloads with controlled conditions.

## When to activate

Model inference, applications, hardware and optimization decisions.

## Operating procedure

1. Define workload and metric
2. Control environment and warmup
3. Repeat runs and report distribution
4. Record hardware, versions and settings
5. Compare quality and resource costs alongside speed.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Conditions are comparable
- [ ] Warmup and variance are handled
- [ ] Settings are recorded
- [ ] Conclusions include trade-offs.

## Common failure modes

- Do not report best single run only
- Avoid background-load confounding
- Do not compare incomparable workloads.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
