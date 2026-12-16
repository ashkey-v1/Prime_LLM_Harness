# Memory and Performance Profiling

Use repeatable measurements to identify bottlenecks before optimizing.

## Workflow
1. Define representative workload, environment, baseline and target metric.
2. Measure end-to-end latency, CPU, peak/resident memory, allocations, I/O and GPU use as relevant.
3. Separate startup, warm-up, steady-state, peak and idle behavior.
4. Use profiling tools to locate hot paths, allocation churn, leaks, contention and blocking I/O.
5. Change one likely bottleneck at a time while preserving correctness.
6. Repeat under comparable conditions and compare distributions, not a single best run.
7. Check memory growth over time and after cleanup; distinguish cache retention from leaks.
8. Verify correctness and regression impact before accepting optimization.

## Principles
- Profile representative workloads, not synthetic microbenchmarks alone.
- Record hardware, versions, configuration, power/thermal state and background load.
- Measure peak memory and steady-state separately.
- Optimization must improve the target metric without unacceptable trade-offs in quality, reliability or complexity.

## Quality gate
Baseline reproducible; bottleneck evidenced by profile; conditions comparable; correctness preserved; improvement material.
