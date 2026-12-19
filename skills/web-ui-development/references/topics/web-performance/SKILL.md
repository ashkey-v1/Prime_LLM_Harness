---
name: web-performance
description: Measure and improve web loading, rendering, interaction latency, asset delivery and runtime cost. Use for performance reviews or slow interfaces.
---

# Web Performance Engineering

Optimize measured user experience, not guesses or a single synthetic score.

## Workflow
1. Define the user-visible problem, target devices/network conditions and performance budget.
2. Capture a reproducible baseline before changing code. Separate lab measurements from field data.
3. Inspect the likely bottleneck: server response, render-blocking resources, image/font delivery, JavaScript cost, layout shifts, long tasks or third-party scripts.
4. Prioritize user-visible loading, responsiveness and visual stability. Choose the smallest intervention that addresses the measured cause.
5. Re-measure under comparable conditions and compare both performance and visual/functionality regressions.

## Diagnostic guidance
- Slow initial content: inspect server response, critical CSS, font loading, image priority and render-blocking scripts.
- Large transfer/bundle: inspect route chunks, duplicate dependencies, unused code and media formats before adding a build plugin.
- Janky interactions/animation: inspect long tasks, layout thrashing, forced synchronous layout and continuous main-thread work.
- Layout shifts: reserve media dimensions, stabilize injected content and avoid late font/layout changes.
- Poor mobile experience: test constrained CPU/network and real device dimensions; desktop emulation alone may miss cost.

## Decision principles
- Measure before and after with the same route, device profile and conditions.
- Prefer responsive images, correct dimensions, modern formats and sensible loading priority.
- Defer noncritical code and media, but never defer essential content in a way that harms usability.
- Avoid premature caching, indiscriminate lazy loading and excessive code splitting.
- Never sacrifice accessibility, content quality or reliability to improve a score.

## Quality gate
Record baseline, change, post-change result, test conditions and any trade-off. Confirm that visual layout, interactions and accessibility remain intact.

## Boundaries
Frontend Development handles ordinary implementation. Creative Motion owns advanced motion craft; this skill measures its runtime cost. Do not optimize without evidence.

## Selective references
- `references/fundamentals.md` — performance metrics and measurement strategy.
