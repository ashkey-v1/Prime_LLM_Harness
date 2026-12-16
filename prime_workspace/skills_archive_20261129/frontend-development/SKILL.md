---
name: frontend-development
description: "Build responsive, accessible browser interfaces with maintainable HTML, CSS and JavaScript or the project's existing framework. Triggers on: Web pages, dashboards, interactive components, responsive layouts and frontend debugging."
---

# Frontend Development

Deliver a coherent interface across devices, input modes and loading states.

## When to activate

Web pages, dashboards, interactive components, responsive layouts and frontend debugging.

## Operating procedure

1. Inspect existing stack, routes, styles and build commands
2. Map content hierarchy, interaction states and responsive behavior
3. Use semantic HTML and the smallest suitable component structure
4. Implement loading, empty, error, success and keyboard states
5. Optimize assets and inspect rendered result when possible.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Layout works at narrow and wide widths
- [ ] Keyboard focus and semantics are usable
- [ ] Interactive states are complete
- [ ] No unexplained build errors remain.

## Common failure modes

- Do not replace the framework without reason
- Avoid fixed-width layouts and inaccessible controls
- Do not ship placeholder content.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
