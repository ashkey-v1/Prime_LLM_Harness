# Embedded C Development: Fundamentals and Decision Guide

## Purpose

Write predictable firmware that respects hardware and real-time constraints.

## Core method

### 1. Identify MCU, clock, toolchain, memory map and board constraints

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Define peripheral ownership, pin mapping, timing and interrupt priorities

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Use fixed-width types, explicit units and bounded buffers

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Keep interrupt handlers short and defer noncritical work

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Handle watchdogs, brownouts, timeouts and invalid sensor data.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Memory and buffer bounds are explicit
- Shared interrupt state is safe
- Timing assumptions are measured
- Fault behavior is defined.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
