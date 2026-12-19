# Experiment Notebook Fundamentals

## Provenance
Every run should have a stable identifier and traceable links to inputs, code, configuration, environment, raw output and derived analysis.

## Environment record
Capture hardware model, CPU/GPU, memory, OS, driver/runtime, package versions, model/checkpoint hash, precision/quantization, power/thermal conditions and relevant background load when they affect results.

## Raw versus derived data
Raw observations are immutable. Cleaning, filtering, aggregation and unit conversion produce derived artifacts with scripts or explicit transformations. Record exclusions and reasons.

## Repeatability
Record seeds, warm-up, cache state, run order, concurrency, timeouts and repetitions. Distinguish repeatability under the same setup from reproducibility on another environment.

## Measurement integrity
Use consistent units and clocks. State whether latency is wall-clock, device time, end-to-end or kernel-only. Record throughput denominator, batch size, memory peak and measurement overhead.

## Notebook structure
Question/hypothesis → environment → inputs → procedure → raw run table → anomalies/deviations → derived analysis → conclusion → limitations and artifact paths.

## Audit
A result is trustworthy only when its path back to raw data is clear and the analysis can be rerun. Never discard failed or inconvenient runs from the record.
