---
name: dependency-management
description: "Select, pin, update and audit software dependencies while controlling compatibility and supply-chain risk. Triggers on: Installing packages, updating libraries, resolving conflicts and preparing releases."
---

# Dependency Management

Add only necessary dependencies and make versions reproducible.

## When to activate

Installing packages, updating libraries, resolving conflicts and preparing releases.

## Operating procedure

1. Inspect current lockfiles and runtime
2. Check license, maintenance and security posture
3. Prefer existing dependencies or standard library
4. Pin and lock versions
5. Test clean installation and rollback.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Dependency purpose is clear
- [ ] Lockfile is updated consistently
- [ ] Licenses are acceptable
- [ ] Clean install is tested.

## Common failure modes

- Do not install arbitrary packages from untrusted sources
- Avoid floating versions in production
- Do not update unrelated dependencies.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
