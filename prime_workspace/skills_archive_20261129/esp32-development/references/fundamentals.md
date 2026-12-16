# ESP32 Development: Fundamentals and Decision Guide

## Purpose

Select the correct ESP32 variant and stack, then validate actual board constraints.

## Core method

### 1. Identify chip, board revision, flash and framework

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Check pin capabilities, boot pins, voltage and peripheral conflicts

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Create minimal build and verify flashing and serial logs

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Add peripherals and networking incrementally with timeouts

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test disconnects, reboot, brownout and sustained operation.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Board and chip variant are correct
- Pin assignments respect constraints
- Credentials are not committed
- Reconnect and recovery paths are tested.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
