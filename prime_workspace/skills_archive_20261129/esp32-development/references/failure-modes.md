# ESP32 Development: Failure Modes and Recovery

## Common mistakes

### 1. ESP32 variants do not share all pins or radios

Stop, preserve the current state and gather evidence before trying a different approach.

### 2. Avoid blocking network calls in critical loops

Stop, preserve the current state and gather evidence before trying a different approach.

### 3. Do not expose device credentials.

Stop, preserve the current state and gather evidence before trying a different approach.

## Recovery sequence

1. Stop if the operation may damage data, hardware or an external service.
2. Preserve the error, logs, inputs and current state.
3. Reproduce the smallest failure case where safe.
4. Test one hypothesis at a time.
5. Apply the narrowest reversible correction.
6. Re-run relevant checks and record remaining uncertainty.

Ask before destructive changes, elevated privileges, external data transfer, new credentials or irreversible actions.
