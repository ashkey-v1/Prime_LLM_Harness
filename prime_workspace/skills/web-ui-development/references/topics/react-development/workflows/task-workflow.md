# React Development Workflow

1. Inspect React version, router, build tool, state/data libraries, component conventions and project scripts.
2. Trace the feature's data source, state ownership, derived values, async lifecycle and cleanup needs.
3. Choose component/state boundaries that fit existing conventions; avoid unnecessary libraries or global state.
4. Implement with explicit data flow, stable list identity, accessible controls and complete async states.
5. Reopen changed files from disk and inspect JSX/TSX, imports, hooks, dependencies and configuration.
6. Run existing lint, typecheck, relevant tests and production build scripts.
7. Exercise the real route and key interactions; inspect console warnings, stale async results, rerenders and effect cleanup.
8. Correct defects and rerun the checks affected by each correction.
9. Report evidence and remaining limitations honestly.
