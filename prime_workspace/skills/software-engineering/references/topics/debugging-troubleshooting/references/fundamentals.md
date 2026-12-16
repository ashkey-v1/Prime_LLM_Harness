# Debugging Fundamentals

## Evidence before intervention
Record expected behavior, actual behavior, exact error, input, environment and recent changes. Preserve logs and state needed to reproduce the problem; redact credentials and private data.

## Reproduction quality
A minimal reproduction removes unrelated components while preserving the failure. For intermittent bugs, collect multiple observations and timing/environment details rather than forcing a single deterministic example.

## Hypothesis testing
Rank plausible causes. For each, identify an observation that would support or falsify it. Choose the cheapest discriminating experiment. Change one relevant variable at a time.

## Root-cause vs symptom
A root cause explains why the failure occurs. A workaround reduces impact but may leave the cause intact. Label workarounds and their limits clearly.

## Common diagnostic dimensions
Inputs and encoding; state transitions; time/order/concurrency; persistence and initialization; permissions and paths; dependency/runtime versions; resource lifetime; network timeouts/retries.

## Regression discipline
After fixing, rerun the original reproduction and test the nearest related boundary. Add an automated regression test when the failure is repeatable and practical; otherwise record a precise manual check.
