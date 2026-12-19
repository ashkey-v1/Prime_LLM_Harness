# Linux Shell Scripting

Write portable, defensive shell scripts and verify behavior under the target shell.

## Workflow
1. Identify shell, version, distro and execution context.
2. Set safe options deliberately; understand their effects rather than copying boilerplate.
3. Quote variable expansions; use arrays in Bash; avoid parsing formatted directory listings.
4. Validate arguments, paths, permissions and required commands before changing state.
5. Use traps for temporary-file cleanup and controlled interruption.
6. Check pipeline failures, command exit codes and partial operations explicitly.
7. Use temporary files plus atomic rename for safe file replacement on the same filesystem.
8. Test paths with spaces/newlines, empty inputs, missing dependencies and permission failures.
9. Run shellcheck where available, syntax-check and execute in a disposable fixture.

## Rules
- Avoid eval, unsafe command composition and unquoted expansions.
- Do not assume GNU utilities on every Unix-like system.
- Avoid global system edits when a project-local change suffices.
- Preserve originals and use dry-run for destructive operations.

## Quality gate
Correct shell syntax; quoted/validated inputs; explicit error handling; cleanup; safe path handling; fixture tests.
