# Sensor Integration and Calibration: Fundamentals and Decision Guide

## Purpose

Turn raw measurements into trustworthy data with documented uncertainty.

## Core method

### 1. Read datasheet for supply, interface, range, accuracy and timing

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Check voltage, pull-ups, wiring, grounding and decoupling

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Confirm raw communication before conversions

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Apply correct units and calibration only when justified

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Compare against reference and handle stale or implausible readings.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Electrical ratings are respected
- Units and formulas are correct
- Calibration reference is documented
- Invalid readings cannot appear valid.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
