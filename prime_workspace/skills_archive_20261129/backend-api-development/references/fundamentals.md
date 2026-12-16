# Backend and API Development: Fundamentals and Decision Guide

## Purpose

Make contracts predictable and protect data at trust boundaries.

## Core method

### 1. Define resources, operations, schemas and error semantics

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Validate inputs and authorize sensitive operations at boundaries

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Separate business logic from transport and persistence

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Set timeouts, bounded retries, idempotency and rate limits

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test success, invalid input, authorization and downstream failure.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- API contracts are documented
- Authentication and authorization are distinct
- Errors do not leak internals
- Retries cannot duplicate actions.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
