---
name: web-accessibility
description: "Apply accessibility standards to semantics, keyboard use, contrast, motion, forms and assistive technology. Triggers on: Building or auditing websites, forms, navigation, dialogs, media and interactive components."
---

# Web Accessibility

Make core tasks perceivable, operable, understandable and robust.

## When to activate

Building or auditing websites, forms, navigation, dialogs, media and interactive components.

## Operating procedure

1. Start with semantic HTML and native controls
2. Ensure keyboard operation, visible focus and sensible order
3. Provide labels, instructions and associated errors
4. Check contrast, zoom, reflow and target sizes
5. Respect reduced motion and manually test representative assistive technology flows.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] No keyboard traps
- [ ] Form errors identify fields
- [ ] Content works at zoom and narrow widths
- [ ] Automated and manual test limits are recorded.

## Common failure modes

- Do not add ARIA when native semantics work
- Automated scores do not prove conformance
- Never remove focus outlines without replacement.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
