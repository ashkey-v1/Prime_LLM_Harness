---
name: experiment-notebook
description: Maintain reproducible experiment records for hardware, software, models and research measurements.
---

# Experiment Notebook and Reproducibility

Make every result traceable to the exact setup, inputs and procedure. Preserve raw observations so later analysis can be independently checked.

## Workflow
1. Assign an experiment ID and state the question, hypothesis and primary metric.
2. Record date/time, operator, hardware, OS/runtime, software/model versions, configuration, dependencies and relevant environment conditions.
3. Record input dataset/source, preprocessing, seeds, units, measurement method and protocol.
4. Preserve raw outputs and logs separately from cleaned or derived results.
5. Record each run, including failures, retries, anomalies, deviations and exclusions with reasons.
6. Calculate summary statistics and variability; retain scripts/notebooks that generate derived results.
7. Compare runs only when conditions are equivalent or differences are explicitly modeled.
8. Reopen the saved notebook, data, scripts and exports; verify paths, metadata, units, run IDs and reproducibility.
9. Summarize limitations and exact steps needed to repeat the experiment.

## Record structure
Question and hypothesis → environment/configuration → inputs and method → raw run records → derived analysis → deviations → conclusion and limitations → artifact locations.

## Integrity rules
- Never silently edit raw data. Store corrected/cleaned data as a separate derived artifact with transformation steps.
- Do not omit failed runs or selectively report only favorable results.
- Do not compare different model quantizations, thermal states, power limits, datasets or software versions as if identical.
- Record warm-up, cache state, background load and repeated-trial count for performance tests.
- Keep secrets and personal data out of logs; redact safely without destroying reproducibility.

## Quality gate
A second person can identify the exact setup, trace every summary to raw observations, rerun the analysis and understand exclusions and anomalies.

## Selective references
- `references/fundamentals.md` — provenance, metadata and reproducibility.
- `references/failure-modes.md` — missing metadata and non-comparable runs.
- `workflows/task-workflow.md` — notebook lifecycle.
- `tests/validation-checklist.md` — record integrity.
