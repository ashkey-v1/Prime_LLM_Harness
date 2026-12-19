# Performance Benchmarking Fundamentals

## Metric definitions
Latency needs a boundary and percentile; throughput needs a denominator and interval; memory needs peak/resident/allocated definition; power needs measurement source and sampling interval.

## Workload validity
Use representative input sizes, concurrency, request mix and quality requirements. Include cold-start and steady-state measurements when both matter.

## Experimental control
Fix hardware, versions, configuration, power mode and background load. Record warm-up, cache state, repetitions and test order. Randomize order only when it reduces drift and does not violate warm-up assumptions.

## Statistical reporting
Report median and spread/percentiles, not only best run. Use enough repetitions to characterize variability. Treat tiny differences within noise as inconclusive.

## Fair comparisons
Match hardware, model/version/quantization, precision, batch size, context length, input/output lengths and measurement boundaries. Label vendor claims, independent results and local measurements separately.

## Quality and cost
Speed is not the only metric. Include accuracy/quality, memory, energy, stability and operational complexity when relevant.
