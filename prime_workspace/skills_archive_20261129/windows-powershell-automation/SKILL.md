---
name: windows-powershell-automation
description: "Automate Windows workflows with object pipelines, explicit error handling and scoped permissions. Triggers on: PowerShell scripts, Windows developer tasks and administrative diagnostics."
---

# PowerShell Automation

Prefer structured objects and scoped operations over fragile text parsing.

## When to activate

PowerShell scripts, Windows developer tasks and administrative diagnostics.

## Operating procedure

1. Inspect PowerShell version and execution context
2. Use approved cmdlets and object pipelines
3. Validate paths and parameters
4. Handle terminating and nonterminating errors
5. Test with WhatIf or dry-run where supported.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Scripts work in stated PowerShell version
- [ ] Errors are surfaced
- [ ] Changes are scoped
- [ ] Sensitive values are protected.

## Common failure modes

- Do not use Invoke-Expression on untrusted data
- Avoid global policy changes
- Do not suppress errors silently.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
