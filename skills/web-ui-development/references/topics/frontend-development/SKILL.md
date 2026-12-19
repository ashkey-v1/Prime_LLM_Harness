---
name: frontend-development
description: Implement and debug browser interfaces with HTML, CSS, JavaScript and the project's existing framework.
---

# Frontend Development

This is the implementation guide for browser-side code. Use it after the parent Web UI Development skill when a task requires HTML, CSS, JavaScript, responsive layout, browser interactions or frontend debugging.

## Short workflow

1. Inspect the relevant entry points, components, styles, assets and existing scripts. Do not scan unrelated parts of the project.
2. Trace the current markup, state and event flow. Identify the smallest files that need to change.
3. Implement with the project's existing stack. Prefer semantic HTML, CSS Grid/Flexbox, fluid sizing and native browser APIs where they are sufficient.
4. Make interactive states explicit: pending, success, failure, disabled and focus states where relevant. Preserve user input on failure and prevent duplicate submissions.
5. Reopen changed files from disk. Check markup, CSS, imports, paths and accidental truncation.
6. Run applicable existing checks. If a browser preview is available, test the actual page at narrow and wide widths and exercise key interactions.
7. Fix defects and rerun affected checks. Report what was tested and what could not be verified.

## Layout and CSS

- Use Grid for two-dimensional composition and Flexbox for one-dimensional alignment.
- Prefer intrinsic sizing, min/max constraints and fluid units over fixed widths.
- Use breakpoints when the content or interaction requires them, not for device-brand targeting.
- Scope styles to components or clear page regions. Avoid global selector leakage and specificity escalation.
- Reserve absolute positioning for overlays and local composition, not the main page skeleton.
- Give images and media dimensions or aspect ratios to prevent layout shifts.

## Interaction and debugging

- Use native controls and browser APIs when adequate.
- Provide useful validation and error feedback; never silently discard user input.
- For async work, prevent duplicate submissions, stale UI and lost input.
- To debug: reproduce the issue, inspect DOM/computed styles/network/console, isolate the responsible layer, test one hypothesis, make a focused change and retest.
- Do not patch symptoms with arbitrary z-index values, `!important` or timeouts without identifying the cause.

## Boundaries

- Do not replace the framework or add dependencies without a concrete reason.
- Do not invent content or claim decorative controls work.
- This guide does not authorize package installation, deployment, destructive changes or external research.
- Use React Development only for React-specific architecture/state; use Web Accessibility for a dedicated accessibility audit.

## Optional references

Read one only when it answers a concrete question:
- `references/fundamentals.md` — browser layout, rendering, CSS and interaction fundamentals.
- `references/failure-modes.md` — recovery from a reproduced frontend failure.
- `workflows/task-workflow.md` — expanded checklist for unusually complex frontend tasks.

Do not load these references by default. Do not repeat a read that has already succeeded.
