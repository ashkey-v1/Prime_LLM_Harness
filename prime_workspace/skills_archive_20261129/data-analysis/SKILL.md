---
name: data-analysis
description: "Inspect, clean, transform and analyze datasets with reproducible methods and clear communication. Triggers on: CSV/Excel data, exploratory analysis, reporting and measurement."
---

# Data Analysis

Understand data quality before interpreting patterns.

## When to activate

CSV/Excel data, exploratory analysis, reporting and measurement.

## Operating procedure

1. Identify origin, schema, units, grain and question
2. Check missing values, duplicates, outliers and sampling bias
3. Document transformations and preserve raw input
4. Use statistics and visualizations suited to variable types
5. Present findings with caveats and implications.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Units, filters and row counts are documented
- [ ] Raw data is recoverable
- [ ] Charts use honest scales
- [ ] Conclusions stay within evidence.

## Common failure modes

- Do not silently drop records
- Avoid misleading axes
- Do not infer causation from observational patterns.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
