# Agent and Tool Design: Fundamentals

## Purpose

Keep tools small, explicit and policy-enforced outside the model.

## Core method

### 1. Define one purpose and strict argument schema per tool

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Separate read from write actions

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Validate inputs and outputs

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Enforce permissions in host code

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Add timeouts, idempotency and tests for misuse.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Tool contracts are narrow
- Host enforces permissions
- Errors are structured
- Side effects are auditable.
