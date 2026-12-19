# JavaScript and TypeScript Fundamentals

## Runtime boundaries
JavaScript types do not validate JSON, URL parameters, storage, environment variables or API responses. Parse and validate untrusted data at runtime.

## Async semantics
Promises represent eventual completion; handle rejection paths, cancellation and stale results deliberately. Avoid floating promises. Understand event-loop blocking and microtask/task ordering when timing matters.

## Type design
Use unions to model distinct states, narrow unknown data at boundaries and keep public interfaces explicit. Avoid any/unsafe casts that silence uncertainty. Types should describe valid states, not merely mirror arbitrary data.

## Modules and mutation
Follow the project's ESM/CommonJS mode. Avoid accidental shared mutable state and hidden side effects. Use immutable updates where state identity matters.

## Browser/server safety
Avoid unsafe HTML insertion and shell interpolation. Encode/validate according to context; keep secrets out of client bundles and logs.
