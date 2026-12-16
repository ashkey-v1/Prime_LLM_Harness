# Testing and Quality Engineering: Fundamentals and Decision Guide

## Purpose

Match test effort to risk and provide reproducible evidence.

## Core method

### 1. Identify critical behaviors, invariants and failure modes

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Select unit, integration, system or manual tests appropriate to risk

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Cover normal paths, boundaries, invalid input, permissions and recovery

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Use deterministic fixtures and isolate external services

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Run targeted tests then broader suites and report scope accurately.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Tests assert behavior
- Important edge cases and permissions are covered
- Failures are not hidden
- Results identify command and scope.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
