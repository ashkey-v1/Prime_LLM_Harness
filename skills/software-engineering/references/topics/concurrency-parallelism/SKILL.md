---
name: concurrency-parallelism
description: Design and debug async, threaded and multi-process work with explicit ownership, synchronization, cancellation and bounded resources.
---

# Concurrency and Parallelism

Make state ownership and task lifecycle explicit before introducing parallelism. Concurrency can improve throughput or responsiveness, but also adds races, deadlocks, ordering bugs and shutdown complexity.

## Choose the model
- **Async I/O:** many waiting network/disk operations; keep blocking work off the event loop.
- **Threads:** blocking I/O or shared-memory work when runtime semantics permit; protect shared mutable state.
- **Processes:** CPU-bound parallelism or isolation when process and serialization overhead is justified.
- **Single-threaded event loop:** often simplest for coordinated I/O and state transitions.

## Workflow
1. Identify shared mutable state, ownership, task lifetime and ordering requirements.
2. Measure whether the bottleneck is CPU, I/O, lock contention or external latency.
3. Choose one concurrency model and define cancellation, timeout and shutdown behavior.
4. Bound worker counts, queues, buffers, retries and in-flight requests.
5. Use synchronization or message passing consistently; minimize shared mutable state.
6. Test races, duplicate work, partial failure, cancellation, backpressure and clean shutdown.
7. Reopen changed files, run tests and stress the relevant workflow with safe data.

## Failure patterns
Watch for deadlocks, lock-order inversion, starvation, lost wakeups, stale results, unbounded queues, leaked tasks and blocking calls inside async loops. Do not assume the Python GIL or a runtime scheduler removes race conditions.

## Selective references
- `references/fundamentals.md` — execution models and synchronization.
