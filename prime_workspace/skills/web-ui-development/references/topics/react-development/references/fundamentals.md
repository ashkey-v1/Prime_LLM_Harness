# React Fundamentals

## State ownership
Place state at the lowest common ancestor that needs to read or update it. Keep transient UI state local. Lift state only when multiple components genuinely coordinate. Derive values during render instead of storing duplicate state.

## State categories
Keep these concepts distinct:
- **Server state:** remote records, freshness, loading and errors.
- **URL state:** shareable navigation/filter/search state.
- **Form state:** input values, validation and submission lifecycle.
- **Ephemeral UI state:** open panels, selected tabs, temporary feedback.

Choose libraries only when existing project needs justify them; do not introduce a global store or query library by default.

## Effects and events
Effects synchronize React with external systems (subscriptions, browser APIs, imperative widgets). User actions belong in event handlers; derived values belong in render. Every effect should have intentional dependencies and cleanup. Avoid effects that copy props into state or create state-update loops.

## Component boundaries
Split components when a region has a distinct responsibility, state lifecycle, reuse need or meaningful test boundary. Avoid both giant components and one-component-per-element fragmentation. Keep data flow explicit and props purposeful.

## Lists and identity
Use stable keys that represent item identity. Index keys are unsafe when items can be inserted, removed or reordered. Avoid mutating state objects/arrays in place.

## Async behavior
Handle pending, success, empty and error states. Protect against stale responses when inputs change quickly; cancel requests where possible. Clean up subscriptions and observers. Preserve user input when requests fail.

## Performance
Profile before memoizing. Reduce expensive work and unnecessary rerenders at their source. Use memoization, virtualization and code splitting only when measured or clearly justified.
