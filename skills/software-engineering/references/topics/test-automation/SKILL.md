---
name: test-automation
description: Build and maintain repeatable test runners, fixtures, API/browser automation and CI checks without flaky or destructive behavior.
---

# Test Automation

Automate stable, high-value user journeys. Automation should improve feedback, not create brittle infrastructure that is harder to maintain than the feature.

## Workflow
1. Select a critical workflow and define stable observable outcomes.
2. Choose the lightest layer that exercises the needed boundary: unit runner, API integration, browser automation or CI pipeline.
3. Build isolated fixtures and deterministic test data. Use temporary directories, disposable databases and dedicated test accounts where approved.
4. Prefer semantic selectors and stable test IDs over brittle CSS/XPath tied to layout.
5. Control clocks, random values, network responses and external dependencies where practical.
6. Capture useful artifacts on failure: logs, traces, screenshots, response details and environment metadata without exposing secrets.
7. Run in a clean environment and verify setup/teardown and repeatability.
8. Track flaky tests to their cause; do not hide instability with blind retries or arbitrary sleeps.

## Design principles
- Test externally visible behavior, not implementation trivia.
- Keep tests independent and safe to rerun.
- Use explicit waits for meaningful conditions, not fixed delays.
- Separate test configuration/secrets from production.
- Keep CI fast by running focused checks first and broader suites at appropriate stages.

## Boundary
Testing Quality chooses what confidence is required and what coverage matters. Test Automation implements the machinery that runs those checks.

## Selective references
- `references/fundamentals.md` — deterministic automation and test layers.
