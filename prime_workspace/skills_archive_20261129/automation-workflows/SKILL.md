---
name: automation-workflows
description: "Automate repeatable tasks with clear triggers, bounded actions, retries, observability and human approval at risk boundaries. Triggers on: File workflows, scheduled jobs, local automation and multi-step application processes."
---

# Automation Workflow Design

Automate routine work without uncontrolled side effects.

## When to activate

File workflows, scheduled jobs, local automation and multi-step application processes.

## Operating procedure

1. Describe trigger, inputs, outputs and failure consequences
2. Separate read-only from modifying or sending steps
3. Make operations idempotent and define retry limits
4. Add checkpoints, logs, timeouts and recovery
5. Test duplicate triggers, partial failure and cancellation.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Scope and ownership are clear
- [ ] Retries cannot duplicate side effects
- [ ] Sensitive data is minimized in logs
- [ ] Approval gates cannot be bypassed.

## Common failure modes

- Do not automate irreversible actions without safeguards
- Avoid infinite polling
- Do not store credentials in scripts.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
