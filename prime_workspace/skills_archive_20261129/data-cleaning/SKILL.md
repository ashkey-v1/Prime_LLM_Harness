---
name: data-cleaning
description: "Prepare trustworthy datasets by handling missingness, duplicates, schema drift and invalid records transparently. Triggers on: Messy CSVs, logs, survey data and ML preprocessing."
---

# Data Cleaning and Preparation

Make every transformation explicit and reproducible.

## When to activate

Messy CSVs, logs, survey data and ML preprocessing.

## Operating procedure

1. Profile schema and quality
2. Define invalid and duplicate rules
3. Handle missing values with documented rationale
4. Normalize types and units
5. Compare before/after counts and distributions.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Raw input is preserved
- [ ] Transformations are reproducible
- [ ] Rows removed are counted
- [ ] Units and types are consistent.

## Common failure modes

- Do not silently drop records
- Avoid replacing missing values blindly
- Do not normalize away meaningful outliers.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
