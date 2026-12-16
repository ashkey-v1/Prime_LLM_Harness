# Debugging and Troubleshooting: Fundamentals and Decision Guide

## Purpose

Find the cause rather than masking symptoms.

## Core method

### 1. Capture exact error, expected behavior, actual behavior and environment

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Reproduce the failure with the smallest reliable test case

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Form ranked hypotheses and identify observations that distinguish them

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Change one relevant variable at a time and inspect logs safely

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Fix the root cause, add a regression test and verify neighboring behavior.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Failure is reproduced or limitation stated
- Cause is supported by evidence
- Fix addresses cause and has a regression check
- Unrelated changes are not bundled.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
