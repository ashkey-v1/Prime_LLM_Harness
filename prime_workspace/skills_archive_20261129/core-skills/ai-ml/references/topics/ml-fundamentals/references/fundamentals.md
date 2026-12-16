# Machine Learning Fundamentals: Fundamentals and Decision Guide

## Purpose

Build a valid experiment before optimizing model complexity.

## Core method

### 1. Define target, prediction time, metric and deployment constraints

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Inspect provenance, missingness, leakage, imbalance and labels

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Create baseline and defensible data split

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Choose metrics aligned with error costs

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Compare models reproducibly and analyze errors, calibration and drift.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- No target leakage
- Baseline and metric are appropriate
- Test data stays untouched during tuning
- Results include error analysis.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
