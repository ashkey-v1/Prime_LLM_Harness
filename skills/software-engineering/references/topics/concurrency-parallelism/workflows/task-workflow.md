# Concurrency and Parallelism: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Identify shared mutable state
2. Choose threads, async or processes based on workload
3. Define cancellation and timeout behavior
4. Use bounded queues and synchronization primitives
5. Stress-test races and shutdown.

## Verify

- [ ] Shared state has clear protection
- [ ] Tasks terminate cleanly
- [ ] Queues and retries are bounded
- [ ] Concurrency tests cover shutdown and failure.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
