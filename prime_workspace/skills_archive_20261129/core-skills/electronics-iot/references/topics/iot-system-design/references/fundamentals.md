# IoT System Design: Fundamentals and Decision Guide

## Purpose

Design the complete data path and failure behavior, not just the device demo.

## Core method

### 1. Define sensing goals, sample rate, latency and environment

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Choose device, power, connectivity and offline behavior

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Specify message schema, identity and secure transport

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Design ingestion, storage, visualization and retention

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test network loss, stale data, power interruption and device replacement.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- End-to-end data flow is explicit
- Device identity is protected
- Offline recovery is defined
- Power, cost and retention are considered.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
