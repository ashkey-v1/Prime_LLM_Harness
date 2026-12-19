---
name: web-accessibility
description: Implement and audit accessible web content and interactions, including semantics, keyboard use, focus, forms, contrast, motion and assistive technology.
---

# Web Accessibility

Treat accessibility as a design and implementation requirement from the beginning, not a final automated score.

## Workflow
1. Identify user tasks, interactive components, content types and likely assistive-technology needs.
2. Prefer native semantic HTML and controls. Add ARIA only when native semantics do not express the required role, name, state or relationship.
3. Ensure every control has an accessible name, instructions where needed, logical reading/order and visible keyboard focus.
4. Make all functionality keyboard-operable; manage focus correctly for dialogs, menus, route changes and dynamic updates.
5. Associate validation errors with fields; announce important status changes without flooding screen readers.
6. Check text/non-text contrast, zoom/reflow, target size, captions/transcripts and reduced-motion behavior as relevant.
7. Combine automated checks with manual keyboard and representative assistive-technology testing.

## Decision principles
- Do not use ARIA to recreate a native button, link, checkbox or form control.
- Do not remove focus indicators unless an equally visible replacement exists.
- Do not rely on color, position, sound or animation alone to communicate information.
- Keep focus visible and predictable; restore focus after modal/dialog workflows.
- Ensure errors explain both what happened and how to recover.
- Respect user motion preferences and avoid essential content being available only after animation.

## Quality gate
- Main tasks work with keyboard only.
- Controls have meaningful names, roles, states and relationships.
- Focus order is logical; no traps or hidden-focus failures.
- Content remains usable at zoom and narrow widths.
- Automated results are supplemented with manual checks; limitations are documented.

## Boundaries
This skill reviews inclusive operation. UI/UX Design owns the journey and hierarchy; Frontend Development implements browser behavior. Automated tools cannot prove full conformance.

## Selective references
- `references/fundamentals.md` — semantics, focus, forms and inclusive patterns.
