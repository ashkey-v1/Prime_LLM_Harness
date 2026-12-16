---
name: concurrency-parallelism
description: "Design safe concurrent work using synchronization, message passing, cancellation and bounded resource use. Triggers on: Threads, async tasks, multiprocessing and race-condition debugging."
---

# Concurrency and Parallelism

Make ownership and synchronization explicit before adding parallelism.

## When to activate

Threads, async tasks, multiprocessing and race-condition debugging.

## Operating procedure

1. Identify shared mutable state
2. Choose threads, async or processes based on workload
3. Define cancellation and timeout behavior
4. Use bounded queues and synchronization primitives
5. Stress-test races and shutdown.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Shared state has clear protection
- [ ] Tasks terminate cleanly
- [ ] Queues and retries are bounded
- [ ] Concurrency tests cover shutdown and failure.

## Common failure modes

- Do not assume the GIL solves all races
- Avoid blocking event loops
- Do not create unbounded worker pools.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
