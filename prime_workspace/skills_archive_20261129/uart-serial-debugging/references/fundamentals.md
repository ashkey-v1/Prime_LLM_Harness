# UART and Serial Debugging: Fundamentals

## Purpose

Verify signal levels and framing before interpreting application payloads.

## Core method

### 1. Check TX/RX crossover and common ground

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Confirm logic levels and baud rate

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Match data bits, parity and stop bits

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Inspect framing and buffer overruns

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test with loopback or known-good adapter.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Signal levels are compatible
- Framing matches
- Buffers handle expected bursts
- Logs do not expose credentials.
