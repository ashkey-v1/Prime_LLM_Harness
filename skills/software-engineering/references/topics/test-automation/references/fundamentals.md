# Test Automation Fundamentals

## Determinism
Control data, clocks, randomness, network responses and environment where practical. Tests must not depend on order, arbitrary delays or live production accounts.

## Selectors and waits
Prefer accessible roles/names and stable test identifiers. Wait for observable conditions rather than sleeping a fixed duration. Avoid selectors coupled to CSS layout or incidental DOM structure.

## Isolation
Use temporary directories, disposable databases and isolated test credentials. Ensure setup/teardown runs even when tests fail. Parallel tests must not share mutable fixtures unless explicitly synchronized.

## Diagnostics
Capture enough information to reproduce failure—logs, traces, screenshots, request/response metadata and versions—without exposing secrets or personal data.

## Flakiness
Classify timing, environment, test-data and product causes. Fix the source; retries can mask intermittent defects and should not be used as a substitute for determinism.
