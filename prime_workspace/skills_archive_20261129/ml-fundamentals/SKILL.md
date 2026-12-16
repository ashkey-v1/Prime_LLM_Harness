---
name: ml-fundamentals
description: "Frame ML problems, prepare data, select baseline models and evaluate generalization with sound experimental practice. Triggers on: Classification, regression, clustering, forecasting and introductory ML experiments."
---

# Machine Learning Fundamentals

Build a valid experiment before optimizing model complexity.

## When to activate

Classification, regression, clustering, forecasting and introductory ML experiments.

## Operating procedure

1. Define target, prediction time, metric and deployment constraints
2. Inspect provenance, missingness, leakage, imbalance and labels
3. Create baseline and defensible data split
4. Choose metrics aligned with error costs
5. Compare models reproducibly and analyze errors, calibration and drift.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] No target leakage
- [ ] Baseline and metric are appropriate
- [ ] Test data stays untouched during tuning
- [ ] Results include error analysis.

## Common failure modes

- Do not optimize accuracy on imbalanced data blindly
- Avoid repeated tuning on test set
- Benchmark results do not guarantee reliability.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
