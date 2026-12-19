# Memory and Performance Profiling Fundamentals

## Measurement boundaries
Separate end-to-end latency from component latency; startup from steady state; allocated from resident memory; peak from average; CPU from GPU work. Define what is included.

## CPU profiling
Use sampling profiles for broad hot-path discovery and instrumentation when exact call costs are needed. Account for profiler overhead and background load.

## Memory diagnosis
Distinguish retained objects, allocation churn, fragmentation, caches and true leaks. Observe growth over repeated workload cycles and after cleanup/GC where applicable.

## GPU and accelerator profiling
Record device, driver/runtime, memory allocation, utilization, synchronization and transfer costs. GPU work may appear asynchronous; synchronize only at measurement boundaries.

## Optimization
Establish a reproducible baseline, change one bottleneck at a time and rerun correctness tests. Keep an optimization only when the gain is material and repeatable.

## Reporting
Report workload, hardware/software, configuration, measurement tool, warm-up, repetitions, distribution and profiler overhead. Do not claim performance gains from incomparable runs.
