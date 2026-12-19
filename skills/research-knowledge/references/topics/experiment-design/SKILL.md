---
name: experiment-design
description: Design controlled experiments, engineering tests and A/B comparisons with measurable hypotheses and interpretable outcomes.
---

# Experimental Design

Design experiments that can distinguish competing explanations. A successful run is not useful if the design cannot tell why the result occurred.

## Workflow
1. Translate the question into a falsifiable hypothesis and a primary outcome metric.
2. Define the experimental unit, population, inputs, treatment/factor levels and comparison/control condition.
3. Identify confounders, nuisance variables, measurement error and sources of selection bias.
4. Choose randomization, blocking, pairing or repeated measures to control relevant variation.
5. Estimate sample size or test duration from expected effect, noise, power/precision and practical constraints. State assumptions; do not invent a precise sample size.
6. Predefine protocol, metric calculation, exclusions, stopping rules and analysis before observing outcomes.
7. Run a pilot when instrumentation, safety or feasibility is uncertain.
8. Record deviations and failed runs. Analyze effect size and uncertainty, not just whether a threshold was crossed.
9. Interpret only what the design supports; recommend a follow-up when confounding remains.

## Design choices
- Use controlled experiments when a variable can be manipulated ethically and safely.
- Use observational designs when manipulation is impossible; acknowledge residual confounding.
- Use paired/repeated measures when the same units can be compared reliably; account for carryover and order effects.
- A/B tests need stable assignment, exposure definitions, guardrail metrics and checks for sample-ratio mismatch.
- Avoid changing the primary metric or stopping rule after seeing results.

## Quality gate
Hypothesis is falsifiable; comparison is fair; confounders and measurement are addressed; protocol is reproducible; stopping/analysis rules are explicit; conclusions match design limitations.

## Selective references
- `references/fundamentals.md` — controls, randomization, power and validity.
- `references/failure-modes.md` — bias, leakage and invalid inference.
- `workflows/task-workflow.md` — experiment planning sequence.
- `tests/validation-checklist.md` — design review before execution.
