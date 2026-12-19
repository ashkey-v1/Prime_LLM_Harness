# Automation Workflow Design: Fundamentals and Decision Guide

## Purpose

Automate routine work without uncontrolled side effects.

## Core method

### 1. Describe trigger, inputs, outputs and failure consequences

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Separate read-only from modifying or sending steps

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Make operations idempotent and define retry limits

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Add checkpoints, logs, timeouts and recovery

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test duplicate triggers, partial failure and cancellation.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Scope and ownership are clear
- Retries cannot duplicate side effects
- Sensitive data is minimized in logs
- Approval gates cannot be bypassed.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
