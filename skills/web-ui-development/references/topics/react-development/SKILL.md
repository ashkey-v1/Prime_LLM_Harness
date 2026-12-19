---
name: react-development
description: Design, implement and debug React component composition, hooks, state boundaries, effects and rendering behavior. Use only for React projects.
---

# React Development

Own React-specific architecture and runtime behavior. Do not activate for a plain HTML/CSS/JavaScript project or introduce React into a project that does not use it.

## Workflow
1. Inspect React version, router, build tool, existing state/data libraries, component conventions and current warnings.
2. Trace the feature's data lifecycle: source, ownership, derived values, updates, async states and cleanup.
3. Place state at the lowest common owner that needs it. Keep derivable values derived; avoid mirrored state.
4. Define component boundaries around meaningful responsibilities and reuse—not arbitrary file-size targets.
5. Use effects only to synchronize with external systems. Prefer event handlers for user actions and render-time derivation for computed values.
6. Implement loading/error/empty/success states and accessible controls.
7. Verify interactions, rerenders, cleanup, routing and production build.

## Decision principles
- Prefer controlled, explicit data flow for complex forms and shared state; avoid lifting all state globally.
- Use context for stable cross-tree concerns, not as a default replacement for local state or a server cache.
- Keep server state, URL state, form state and ephemeral UI state conceptually distinct.
- Use stable keys tied to item identity; never use array indices when list order or membership can change.
- Clean up subscriptions, observers, timers and abortable requests.
- Avoid effect loops, stale closures, unnecessary memoization and premature performance tuning.
- Use code splitting and memoization only when measured or clearly justified.

## Diagnosis
When UI is stale or duplicated, inspect state ownership and update identity. When effects repeat, inspect dependencies and external synchronization. When requests race, use cancellation or stale-result protection. When components rerender excessively, profile first and trace which props/state/context changed.

## Mandatory verification
Reopen saved changed files. Run existing lint, typecheck, tests and production build scripts. Exercise the actual route and important interactions; inspect console warnings/errors. Verify effect cleanup and async behavior where relevant. Correct and rerun failures. Never claim a browser check that was not performed.

## Boundaries
Frontend Development handles framework-neutral browser implementation. UI/UX Design owns user journeys and hierarchy. Web Performance handles measurement-led optimization. Do not add state libraries or restructure the app without a concrete need.

## Selective references
- `references/fundamentals.md` — component, state and rendering decisions.
