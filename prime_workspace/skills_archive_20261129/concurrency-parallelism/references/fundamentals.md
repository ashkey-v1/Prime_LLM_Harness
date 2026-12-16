# Concurrency and Parallelism: Fundamentals

## Purpose

Make ownership and synchronization explicit before adding parallelism.

## Core method

### 1. Identify shared mutable state

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Choose threads, async or processes based on workload

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Define cancellation and timeout behavior

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Use bounded queues and synchronization primitives

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Stress-test races and shutdown.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Shared state has clear protection
- Tasks terminate cleanly
- Queues and retries are bounded
- Concurrency tests cover shutdown and failure.
