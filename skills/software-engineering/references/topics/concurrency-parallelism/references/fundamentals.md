# Concurrency Fundamentals

## Execution models
Async tasks interleave while waiting; threads share an address space; processes isolate memory but require communication/serialization. Choose based on CPU vs I/O workload, runtime constraints, latency and failure isolation.

## State ownership
Prefer one owner per mutable state object. Use message passing or immutable snapshots when practical. If shared mutation is necessary, define lock scope, lock order and visibility guarantees.

## Backpressure and cancellation
Bound queues and in-flight work. Define what happens when consumers are slower than producers. Cancellation must release resources and leave state consistent; timeouts alone do not stop work unless cancellation is propagated.

## Lifecycle
Every task/worker needs a start, error, cancellation and shutdown path. Test partial startup, worker failure, queue saturation and shutdown while work is active.

## Diagnosis
Use race detectors, thread dumps, task tracing and event-loop lag measurements when available. Reproduce timing-sensitive defects with controlled barriers/events rather than arbitrary sleeps.
