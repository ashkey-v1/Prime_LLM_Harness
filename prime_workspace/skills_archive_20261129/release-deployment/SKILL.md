---
name: release-deployment
description: "Package and deploy software with reproducible builds, environment separation, health checks and rollback plans. Triggers on: Releases, local services, staging, production and deployment troubleshooting."
---

# Release and Deployment Engineering

Make deployment observable and reversible.

## When to activate

Releases, local services, staging, production and deployment troubleshooting.

## Operating procedure

1. Define artifact and version
2. Separate configuration from secrets
3. Build in a reproducible environment
4. Deploy with health checks and staged rollout
5. Verify and document rollback.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Artifact identity is traceable
- [ ] Secrets are not bundled
- [ ] Health checks reflect real readiness
- [ ] Rollback is tested or documented.

## Common failure modes

- Do not deploy untested builds
- Avoid manual undocumented production edits
- Do not expose debug endpoints.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
