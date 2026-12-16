# I2C Bus Debugging: Fundamentals

## Purpose

Separate electrical bus faults from address and transaction mistakes.

## Core method

### 1. Verify supply, common ground and pull-up values

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Scan addresses with safe bus settings

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Check address pins and datasheet notation

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Inspect clock/data waveforms

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Recover stuck bus and retest each device alone.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Addresses are confirmed from datasheets
- Rise time and voltage are valid
- Bus recovery is tested
- Devices work individually and together.
