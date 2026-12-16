# C++ Development: Fundamentals and Decision Guide

## Purpose

Prefer clear ownership and correctness before micro-optimization.

## Core method

### 1. Inspect compiler, language standard, build system and target platforms

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Define ownership, object lifetime, error behavior and API boundaries

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Prefer RAII, standard containers, algorithms and smart pointers

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Build with useful warnings and add tests or sanitizers

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Profile before optimizing and document platform assumptions.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Resources are released deterministically
- Pointers and references do not outlive objects
- Build standard and flags are explicit
- Warnings and tests are investigated.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
