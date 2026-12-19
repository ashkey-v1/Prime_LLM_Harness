# Command-Line Scripting

Create predictable CLI tools that are safe to rerun and easy to diagnose.

## Workflow
1. Define purpose, supported OS/shell, arguments, defaults, inputs/outputs and exit codes.
2. Resolve paths explicitly; handle spaces, Unicode, relative paths and missing files.
3. Validate all inputs before side effects; reject unexpected values rather than guessing.
4. Provide dry-run/WhatIf for mutations and preview affected resources.
5. Use structured output and meaningful errors; send diagnostics to stderr.
6. Handle interruption, partial failure, cleanup and nonzero exit codes.
7. Avoid shell interpolation; pass arguments as arrays or structured parameters.
8. Test normal, empty, malformed, duplicate, permission-denied and unusual-path cases.
9. Reopen saved script, parse/lint it and run a harmless smoke test.

## Rules
- Do not use broad destructive wildcards or assume current working directory.
- Do not suppress errors or report success after partial failure.
- Do not embed credentials.
- Do not elevate privileges without necessity and approval.

## Quality gate
Arguments validated, paths scoped, dry-run accurate, exit status meaningful, logs safe and script syntax/runtime checked.
