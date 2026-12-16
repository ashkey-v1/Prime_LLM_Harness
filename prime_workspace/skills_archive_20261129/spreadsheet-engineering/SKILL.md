---
name: spreadsheet-engineering
description: "Build and analyze reliable spreadsheets with structured data, formulas, validation, formatting and auditability. Triggers on: Excel workbooks, calculations, data cleaning and spreadsheet automation."
---

# Spreadsheet Engineering

Make formulas inspectable and guard against silent errors.

## When to activate

Excel workbooks, calculations, data cleaning and spreadsheet automation.

## Operating procedure

1. Inspect sheets, dimensions, formulas and hidden content
2. Separate raw inputs, calculations and outputs
3. Use explicit units, validation and consistent formulas
4. Recalculate with compatible engine when available
5. Check formulas, totals, formatting and print layout.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Inputs and formulas are distinguishable
- [ ] Key formulas are independently checked
- [ ] No broken references remain
- [ ] Critical outputs are verified.

## Common failure modes

- Do not overwrite formulas accidentally
- Cached results may be stale
- Avoid unexplained hidden sheets.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
