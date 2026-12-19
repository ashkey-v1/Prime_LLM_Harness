---
name: javascript-typescript
description: Write and debug JavaScript/TypeScript with runtime-safe data handling, explicit async behavior, modularity and project-consistent tooling.
---

# JavaScript and TypeScript

Use the project's existing runtime, module system and strictness. Types improve development but do not validate untrusted runtime data.

## Workflow
1. Inspect runtime and language version, module mode, tsconfig, package scripts and framework conventions.
2. Define inputs/outputs and identify trust boundaries, async work and resource cleanup.
3. Validate external data at runtime; do not treat TypeScript annotations as validation.
4. Keep promises handled, errors propagated intentionally and cancellation/stale-result behavior explicit.
5. Use narrow types and discriminated unions for meaningful states; avoid implicit any and unsafe casts that hide uncertainty.
6. Preserve module-system conventions; do not mix ESM/CommonJS casually.
7. Reopen changed files and run lint, typecheck, tests, build and runtime checks available in the project.

## Common traps
- Floating promises and unhandled rejections.
- Type assertions masking malformed API responses.
- Stale closures, effect loops and missing cleanup.
- Accidental mutation of shared objects.
- Unsafe shell/HTML interpolation.
- Confusing compile-time types with runtime guarantees.

## Selective references
- `references/fundamentals.md` — type boundaries, modules and async.
