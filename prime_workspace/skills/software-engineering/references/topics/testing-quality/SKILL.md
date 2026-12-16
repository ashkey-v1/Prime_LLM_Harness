---
name: testing-quality
description: Design risk-based test strategies and verification evidence for software changes. Use when deciding what must be tested and how confidence should be established.
---

# Testing and Quality Engineering

Choose tests that provide confidence in important behavior, not tests that maximize count or mirror implementation details.

## Workflow
1. Identify user-visible behavior, invariants, critical data and failure modes.
2. Rank risks by likelihood, impact and detectability. Prioritize data loss, security, permissions, concurrency and irreversible operations.
3. Choose the lowest test layer that can reliably detect each risk:
   - Unit: deterministic logic and edge cases.
   - Integration: boundaries between modules, database, filesystem or service.
   - End-to-end/system: critical user workflow across real components.
   - Manual/exploratory: visual, usability, hardware or hard-to-automate behavior.
4. Cover normal paths, boundaries, invalid input, missing resources, permissions, retries, recovery and persistence as relevant.
5. Isolate external systems and use deterministic fixtures, temporary paths and disposable databases.
6. Run focused tests first, then broader relevant suites. Capture exact commands and environment.
7. Inspect failures; do not hide them with broad skips or blind retries. Update tests when behavior legitimately changes.

## Test design principles
- Assert observable outcomes and invariants, not private implementation details.
- Make tests independent, deterministic and clear about setup/cleanup.
- Use property-based, fuzz or stress tests when input/state space warrants it.
- Include regression tests for fixed defects.
- Test negative authorization and failure cases, not only successful requests.
- A test passing proves only the behavior and conditions it covers.

## Verification evidence
Record test layer, scope, command, environment, result and gaps. Separate automated checks from manual inspection. If runtime testing is unavailable, state the residual risk rather than inferring success.

## Boundary
This topic selects test strategy and coverage. Test Automation builds repeatable runners, fixtures, CI and browser/API automation.

## Selective references
- `references/fundamentals.md` — test levels, oracles and risk-based coverage.
