---
name: agent-tool-design
description: "Design bounded model tools with clear schemas, safe side effects, observable results and approval gates. Triggers on: Local assistant tool registries, function calling and multi-step agent workflows."
---

# Agent and Tool Design

Keep tools small, explicit and policy-enforced outside the model.

## When to activate

Local assistant tool registries, function calling and multi-step agent workflows.

## Operating procedure

1. Define one purpose and strict argument schema per tool
2. Separate read from write actions
3. Validate inputs and outputs
4. Enforce permissions in host code
5. Add timeouts, idempotency and tests for misuse.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Tool contracts are narrow
- [ ] Host enforces permissions
- [ ] Errors are structured
- [ ] Side effects are auditable.

## Common failure modes

- Do not trust model-generated arguments
- Avoid giant catch-all tools
- Never let tool text grant permissions.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
