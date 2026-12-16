# Web Performance Fundamentals

## What to measure
Use user-centered metrics: Largest Contentful Paint (LCP) for loading, Interaction to Next Paint (INP) for responsiveness, and Cumulative Layout Shift (CLS) for visual stability. Distinguish real-user/field data from controlled lab runs; they answer different questions.

## Diagnose before optimizing
Classify the bottleneck:
- Server and network: response time, redirects, compression, caching and request waterfalls.
- Critical rendering: render-blocking CSS/JS, font loading and priority of above-the-fold media.
- JavaScript: bundle size, parse/execute time, long tasks and hydration.
- Layout and paint: layout shifts, expensive effects, forced synchronous layout and excessive DOM.
- Third parties: analytics, embeds, widgets and external scripts.

## High-value interventions
Use responsive image sources and correct dimensions; reserve layout space; prioritize the actual largest content element; defer noncritical code; split routes when it reduces initial work; reduce unused dependencies; avoid unnecessary main-thread work.

## Measurement discipline
Record route, viewport/device profile, network/CPU conditions, cache state, run count and tool. Compare like with like. Check both the metric and perceived quality after a change. Avoid treating one Lighthouse run or a single desktop score as ground truth.

## Trade-offs
Lazy loading can delay important content; code splitting can add request overhead; aggressive caching can serve stale data; animation can increase main-thread/GPU cost. Choose based on measured user impact, not a blanket rule.
