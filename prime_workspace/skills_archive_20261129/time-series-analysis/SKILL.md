---
name: time-series-analysis
description: "Analyze temporal data with trend, seasonality, autocorrelation, forecasting and anomaly detection. Triggers on: Sensor logs, telemetry, finance or operational time series."
---

# Time-Series Analysis

Respect time ordering and distinguish real changes from sampling artifacts.

## When to activate

Sensor logs, telemetry, finance or operational time series.

## Operating procedure

1. Inspect timestamps, frequency and missing intervals
2. Plot trend and seasonal structure
3. Check stationarity and autocorrelation as needed
4. Use time-aware validation
5. Compare naive baselines with candidate models.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] No future leakage
- [ ] Time zones and sampling are handled
- [ ] Baseline is included
- [ ] Forecast uncertainty is reported.

## Common failure modes

- Do not randomly shuffle time series splits
- Avoid overfitting complex models
- Do not infer anomalies without context.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
