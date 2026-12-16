---
name: virtualization
description: "Plan and troubleshoot virtual machines, resource allocation, snapshots and host-guest networking. Triggers on: VirtualBox, Hyper-V, VMware or virtualized test environments."
---

# Virtualization and Virtual Machines

Allocate resources realistically and keep recovery paths clear.

## When to activate

VirtualBox, Hyper-V, VMware or virtualized test environments.

## Operating procedure

1. Identify hypervisor and host limits
2. Choose guest OS and virtual hardware
3. Plan CPU, RAM, disk and networking
4. Snapshot before risky guest changes
5. Test guest services and host integration.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Host retains sufficient resources
- [ ] Snapshots are not mistaken for backups
- [ ] Network exposure is understood
- [ ] Guest updates and recovery are planned.

## Common failure modes

- Do not overallocate memory
- Avoid using snapshots as long-term backups
- Do not expose guest services unintentionally.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
