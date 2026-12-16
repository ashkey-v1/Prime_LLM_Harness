---
name: web-performance
description: "Measure and improve loading, rendering, interaction latency and asset cost in browser applications. Triggers on: Slow pages, Core Web Vitals, bundle size, rendering and animation performance."
---

# Web Performance Engineering

Measure real bottlenecks before applying optimizations.

## When to activate

Slow pages, Core Web Vitals, bundle size, rendering and animation performance.

## Operating procedure

1. Capture baseline and target devices
2. Inspect network, bundle and rendering traces
3. Prioritize LCP, INP and CLS causes
4. Optimize images, fonts, code splitting and main-thread work
5. Retest on representative hardware.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Before and after measurements are recorded
- [ ] Visual quality is preserved
- [ ] No optimization creates accessibility regressions
- [ ] Results are device-aware.

## Common failure modes

- Do not optimize only synthetic scores
- Avoid premature caching
- Do not defer critical content.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
