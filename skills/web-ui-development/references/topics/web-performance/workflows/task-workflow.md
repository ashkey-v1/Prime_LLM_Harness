# Web Performance Workflow

1. Define the slow user journey, target devices/network and measurable goal.
2. Capture a reproducible baseline; record route, viewport, device profile, network/CPU, cache state and tool.
3. Inspect network waterfalls, bundle cost, rendering traces, long tasks, layout shifts and third-party work.
4. Identify the dominant bottleneck before selecting an optimization.
5. Make one focused change at a time; avoid unrelated refactors.
6. Reopen changed files and run relevant lint/type/test/build checks.
7. Repeat measurements under comparable conditions and compare user-visible behavior as well as metrics.
8. Check for visual, accessibility, reliability or caching regressions; correct and retest.
9. Report before/after evidence and test conditions. If no baseline exists, state that the result is qualitative.
