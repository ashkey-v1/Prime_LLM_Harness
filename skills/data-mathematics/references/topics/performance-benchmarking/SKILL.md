# Performance Benchmarking

Measure comparable workloads under controlled conditions and report variability.

## Workflow
1. Define workload, metric, measurement boundary and target decision.
2. Fix hardware/software/configuration and document environment.
3. Control warm-up, cache state, background load, power/thermal state and concurrency.
4. Use representative inputs and repeat enough trials to characterize variation.
5. Record latency percentiles, throughput, memory, power and quality where relevant.
6. Compare distributions and uncertainty; do not report only the fastest run.
7. Check correctness/quality alongside speed and resource cost.
8. Reopen result files and verify units, run IDs, configuration, calculations and charts.

## Benchmark integrity
- Distinguish cold start from warm steady state.
- Define whether latency includes queueing, tokenization, I/O, network and postprocessing.
- State throughput denominator and batch size.
- Do not compare different model versions, quantizations or workloads as equivalent.
- Use a simple baseline and repeatability check before complex benchmarking.

## Quality gate
Conditions comparable; metrics defined; warm-up/variance handled; configurations recorded; quality and resource trade-offs included.
