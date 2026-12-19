---
name: nodejs-development
description: Build Node.js services, scripts and CLI tools with safe asynchronous I/O, process lifecycle, package discipline and observability.
---

# Node.js Development

Treat process lifecycle, streams and asynchronous failures as first-class parts of the program.

## Workflow
1. Inspect Node version, package manager, module mode, scripts, runtime flags and deployment assumptions.
2. Define the CLI/service contract: arguments, environment, input/output, exit codes, API routes and signals.
3. Use async I/O for waiting operations; avoid blocking the event loop with synchronous heavy work.
4. Handle streams with backpressure and cleanup. Bound buffers and concurrent operations.
5. Validate paths and inputs; avoid shell interpolation with untrusted values.
6. Handle errors and process signals; close servers, streams, workers and database connections predictably.
7. Keep dependencies minimal and lock versions. Run tests and verify process exit behavior on success and failure.
8. Reopen saved files and inspect package/config changes; run the actual CLI/service smoke path.

## Reliability rules
- No unhandled rejections or silent swallowed errors.
- Timeouts and cancellation for external operations.
- No unbounded retries, buffers or worker pools.
- Do not log secrets or sensitive request bodies.
- Use structured logs and meaningful exit codes.

## Selective references
- `references/fundamentals.md` — event loop, streams and process lifecycle.
