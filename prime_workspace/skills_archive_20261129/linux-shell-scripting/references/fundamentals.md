# Linux Shell Scripting: Fundamentals

## Purpose

Make shell scripts explicit about errors, paths and side effects.

## Core method

### 1. Choose Bash or POSIX shell intentionally

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Quote variables and validate arguments

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Use strict modes thoughtfully

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Handle pipelines and temporary files safely

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test spaces, empty inputs and interruption.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Quoting prevents word splitting
- Temporary files are cleaned
- Exit codes propagate
- Destructive operations have dry-run or confirmation.
