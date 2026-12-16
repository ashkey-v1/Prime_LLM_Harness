---
name: frontend-development
description: Implement and debug browser interfaces with HTML, CSS, JavaScript and the project's existing framework. Use for components, layouts, forms, responsive behavior and browser bugs.
---

# Frontend Development

Own browser-side implementation and runtime behavior. Translate the design and requirements into semantic, maintainable code that behaves correctly across viewport sizes and input methods.

## Workflow
1. Inspect entry points, framework/version, routes, component conventions, styles, assets, package scripts and current errors.
2. Identify the smallest set of files/components that should change. Trace existing data and event flow before editing.
3. Choose native browser capabilities first; use abstractions only when they reduce real complexity or match project conventions.
4. Implement semantic HTML, predictable CSS layout, explicit interaction states and resilient behavior.
5. Handle loading, empty, error, success, disabled and focus states relevant to the feature.
6. Test behavior at narrow/wide widths, keyboard operation and relevant browsers. Check network and console errors.

## Implementation judgment
- Prefer layout primitives (Grid/Flexbox) over brittle absolute positioning for page structure.
- Use fluid sizing and content-driven breakpoints; avoid fixed widths that cause overflow.
- Keep CSS scope intentional; avoid accidental global selectors and specificity escalation.
- Separate content, state and presentation enough to keep components understandable without overengineering.
- Use native form controls and browser APIs when adequate.
- Prevent duplicate submissions, stale UI, race conditions and lost user input in asynchronous flows.
- Provide useful validation and error feedback; never silently discard user input.
- Avoid adding dependencies for a small effect that CSS or native APIs already handle.

## Debugging
Reproduce the issue, inspect the DOM/computed styles/network/console, isolate the smallest failing layer, form a testable hypothesis, change one cause at a time and retest the original reproduction plus nearby regressions. Do not patch symptoms with arbitrary z-index values, !important or timeouts without understanding the cause.

## Mandatory file verification
After each logical edit batch, reopen every changed file from disk and inspect the saved contents. Check paths/imports, markup nesting, CSS syntax, configuration shape and accidental truncation. Run the project's actual lint/type/test/build scripts where available. Start the app and inspect the rendered result when possible. Fix and retest discovered errors; report checks that could not be run.

## Quality gate
- Content and controls remain usable at narrow and wide widths.
- Semantics, labels, focus order and keyboard operation are sound.
- Interactive and async states have visible, accurate feedback.
- No new console, network, build or test errors remain unexplained.
- No unrelated files or existing behavior were changed unintentionally.

## Boundaries
Use React Development for React-specific state, hooks and component architecture. Use UI/UX Design for journey/hierarchy decisions. Use Web Accessibility for a dedicated audit or complex assistive-technology behavior. This guide does not grant filesystem, package-install or deployment permissions.

## Selective references
- `references/fundamentals.md` — browser layout, rendering and implementation choices.
