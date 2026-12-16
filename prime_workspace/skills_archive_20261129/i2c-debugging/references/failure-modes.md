# I2C Bus Debugging: Failure Modes and Recovery

## Common mistakes

### 1. Do not blindly copy scanner results

Stop, preserve current state and gather evidence before changing course.

### 2. Avoid excessive pull-up strength

Stop, preserve current state and gather evidence before changing course.

### 3. Do not connect mixed voltage buses directly.

Stop, preserve current state and gather evidence before changing course.

## Recovery sequence

1. Stop if data, hardware or an external service may be damaged.
2. Preserve errors, logs, inputs and current state.
3. Reproduce the smallest failure case where safe.
4. Test one hypothesis at a time.
5. Apply the narrowest reversible correction.
6. Re-run relevant checks and record remaining uncertainty.

Ask before destructive changes, elevated privileges, external data transfer or irreversible actions.
