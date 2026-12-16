---
name: memory-performance-profiling
description: "Measure CPU, memory, allocation and latency behavior to identify and validate performance bottlenecks. Triggers on: Slow programs, memory growth, leaks and resource-constrained deployments."
---

# Memory and Performance Profiling

Use profiling evidence and repeatable workloads to guide optimization.

## When to activate

Slow programs, memory growth, leaks and resource-constrained deployments.

## Operating procedure

1. Define workload and baseline
2. Choose profiler and metrics
3. Locate hot paths and allocation sources
4. Change one bottleneck at a time
5. Compare results and check correctness.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Baseline and optimized measurements are comparable
- [ ] Memory ownership is understood
- [ ] No correctness regression
- [ ] Optimization benefit is material.

## Common failure modes

- Do not infer bottlenecks from code appearance
- Avoid premature micro-optimization
- Do not profile unlike workloads.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
