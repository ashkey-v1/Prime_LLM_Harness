# Software Architecture: Fundamentals and Decision Guide

## Purpose

Choose the smallest architecture that meets requirements and leaves sensible extension points.

## Core method

### 1. Identify responsibilities, users, runtime boundaries and constraints

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Map existing modules and data flows before proposing changes

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Define interfaces, ownership, failure boundaries and configuration

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Compare alternatives using complexity, reliability, privacy and maintainability

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Plan incremental migration with compatibility, rollback and decision notes.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Every component has a clear responsibility
- Dependencies flow in an understandable direction
- Failure and recovery are considered
- No infrastructure is added without a concrete need.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
