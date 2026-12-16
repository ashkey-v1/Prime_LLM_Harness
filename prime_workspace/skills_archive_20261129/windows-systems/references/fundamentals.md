# Windows Systems: Fundamentals and Decision Guide

## Purpose

Use native, reversible workflows and protect system configuration.

## Core method

### 1. Identify Windows version, shell and project environment

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Inspect paths, process state, services, logs and variables

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Prefer scoped PowerShell commands and project-local configuration

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Back up files before modifications

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Verify results in a fresh process or terminal.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Commands match actual shell
- Project venv and system Python are not confused
- Changes are scoped and reversible
- Prohibited system changes are not attempted.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
