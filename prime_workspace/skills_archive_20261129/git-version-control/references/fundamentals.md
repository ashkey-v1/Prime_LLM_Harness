# Git and Version Control: Fundamentals and Decision Guide

## Purpose

Preserve recoverability and make changes easy to review.

## Core method

### 1. Inspect repository status, branch, remotes and uncommitted work

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Understand requested change and avoid unrelated edits

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Stage only intended files and inspect staged diff

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Resolve conflicts by understanding both sides

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Verify status and summarize commits and remaining work.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- No user changes are overwritten
- Diffs contain intended modifications
- Conflict resolutions preserve behavior
- Destructive history operations require approval.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
