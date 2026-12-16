# Speech Synthesis and Voice Output: Failure Modes and Recovery

## Common mistakes

### 1. Do not stream arbitrary fragments that sound unnatural

Stop, preserve current state and gather evidence before changing course.

### 2. Avoid blocking the assistant loop

Stop, preserve current state and gather evidence before changing course.

### 3. Respect user voice and recording preferences.

Stop, preserve current state and gather evidence before changing course.

## Recovery sequence

1. Stop if data, hardware or an external service may be damaged.
2. Preserve errors, logs, inputs and current state.
3. Reproduce the smallest failure case where safe.
4. Test one hypothesis at a time.
5. Apply the narrowest reversible correction.
6. Re-run relevant checks and record remaining uncertainty.

Ask before destructive changes, elevated privileges, external data transfer or irreversible actions.
