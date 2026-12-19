# Linux Shell Scripting Fundamentals

## Portability
Identify target shell and utility variants. Avoid assuming GNU-only flags when scripts must run on BSD/macOS or minimal containers.

## Quoting and data
Quote expansions, use arrays in Bash and avoid parsing directory listings. Handle filenames containing spaces, newlines and leading hyphens.

## Error behavior
Understand pipeline exit status, subshells, traps and signal handling. Do not assume strict-mode flags eliminate all failure cases.

## Safe file operations
Use temporary files in the destination filesystem and atomic rename where possible. Check permissions and target scope before modifying files.

## External commands
Check command availability and versions. Pass arguments without eval/string interpolation; validate external input before use.

## Validation
Run syntax checks and shellcheck where available, then execute against disposable fixtures including malformed input, missing dependencies and interruption.
