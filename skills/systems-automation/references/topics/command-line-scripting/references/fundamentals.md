# Command-Line Scripting Fundamentals

## Interface contract
Define arguments, defaults, accepted formats, output streams, exit codes and supported shell/platform. Fail clearly on invalid input.

## Path safety
Resolve paths explicitly; handle spaces, Unicode and symlinks. Check that targets remain within the intended scope before writes or deletion.

## Process execution
Pass arguments as structured arrays rather than interpolated command strings. Capture exit codes and stderr separately; do not parse formatted human output when structured output exists.

## Idempotency and dry-run
Repeated invocation should not duplicate side effects. Dry-run must accurately describe planned changes without mutating state.

## Cleanup and interruption
Use temporary files, atomic replacement and guaranteed cleanup. Define behavior for interruption and partial completion.

## Testing
Use disposable fixtures for empty/malformed inputs, unusual paths, permissions, missing dependencies and failure exits. Reopen and syntax-check the saved script.
