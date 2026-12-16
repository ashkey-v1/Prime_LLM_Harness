# Linux Systems: Fundamentals and Decision Guide

## Purpose

Inspect first, make reversible changes and protect system integrity.

## Core method

### 1. Identify distribution, kernel, privileges, filesystem and service manager

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Inspect processes, logs, disk, memory, network and configuration

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Prefer documented package managers and allowlisted commands

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Back up configuration and validate syntax before restart

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Use least privilege and verify service health.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Commands match detected distribution and shell
- System changes are approved
- Backups exist before risky edits
- Service status and logs confirm results.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
