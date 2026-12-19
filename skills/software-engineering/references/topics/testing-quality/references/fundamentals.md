# Testing and Quality Fundamentals

## Test oracles
A test needs an expected outcome derived from requirements, invariants or a trusted reference. A test that merely repeats the implementation can preserve the same bug.

## Test layers
- Unit tests isolate deterministic logic.
- Integration tests exercise real module boundaries such as database, filesystem or service adapters.
- End-to-end tests validate a complete user journey and are slower/more environment-sensitive.
- Manual/exploratory checks cover visual, usability, hardware and unusual scenarios.

## Risk-based coverage
Prioritize tests where failure is costly: data loss/corruption, access control, persistence, concurrency, irreversible actions and critical user workflows. Cover boundaries, invalid inputs, empty/missing values and recovery.

## Isolation and determinism
Use disposable fixtures, temporary directories, fake clocks/randomness and controlled external-service responses. Tests should clean up after themselves and not depend on order, real accounts or live user data.

## Confidence limits
A green test suite only establishes that the executed tests passed under the recorded conditions. State missing integration, environment or manual coverage explicitly.
