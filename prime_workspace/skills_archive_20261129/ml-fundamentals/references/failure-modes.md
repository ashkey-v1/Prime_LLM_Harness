# Machine Learning Fundamentals: Failure Modes and Recovery

## Common mistakes

### 1. Do not optimize accuracy on imbalanced data blindly

Stop, preserve the current state and gather evidence before trying a different approach.

### 2. Avoid repeated tuning on test set

Stop, preserve the current state and gather evidence before trying a different approach.

### 3. Benchmark results do not guarantee reliability.

Stop, preserve the current state and gather evidence before trying a different approach.

## Recovery sequence

1. Stop if the operation may damage data, hardware or an external service.
2. Preserve the error, logs, inputs and current state.
3. Reproduce the smallest failure case where safe.
4. Test one hypothesis at a time.
5. Apply the narrowest reversible correction.
6. Re-run relevant checks and record remaining uncertainty.

Ask before destructive changes, elevated privileges, external data transfer, new credentials or irreversible actions.
