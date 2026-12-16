---
name: docker-containers
description: "Build and operate containers with minimal images, explicit configuration, health checks and safe volume/network boundaries. Triggers on: Dockerfiles, compose stacks, reproducible dev environments and deployment."
---

# Docker and Containers

Use containers to package dependencies, not to obscure system behavior.

## When to activate

Dockerfiles, compose stacks, reproducible dev environments and deployment.

## Operating procedure

1. Inspect host runtime and project requirements
2. Choose trusted base image and pin versions
3. Run as non-root with minimal capabilities
4. Define volumes, networks and health checks
5. Scan and test image behavior.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Image is reproducible
- [ ] Secrets are externalized
- [ ] Container privileges are minimal
- [ ] Persistent data paths are explicit.

## Common failure modes

- Do not run privileged containers by default
- Avoid baking credentials into layers
- Do not assume container isolation is a complete security boundary.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
