# Hardware Communication Protocols: Fundamentals and Decision Guide

## Purpose

Verify the physical bus and protocol transaction before debugging application logic.

## Core method

### 1. Identify protocol, voltage, pins, clock and topology

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Check ground, pull-ups, termination and wiring

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Confirm address, mode, baud, polarity, phase and bit order

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Capture transactions with logs or logic analyzer

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Validate framing, acknowledgements, timeouts and recovery.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Electrical and timing constraints match datasheets
- Settings agree at both ends
- Errors and recovery are handled
- Waveforms or logs support diagnosis.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
