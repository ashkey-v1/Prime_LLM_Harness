# SPI Peripheral Design: Fundamentals

## Purpose

Treat mode, chip select and timing as part of each device contract.

## Core method

### 1. Read device timing diagrams

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Set CPOL, CPHA, bit order and clock

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Manage chip select and bus ownership

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Validate command and response framing

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test shared bus devices at conservative speed.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Each device uses correct mode
- Chip-select timing meets datasheet
- Bus sharing is deterministic
- Signal integrity is verified.
