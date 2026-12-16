---
name: networking-fundamentals
description: "Diagnose IP networking, DNS, routing, ports, TLS, HTTP and connectivity across local and remote systems. Triggers on: Connection failures, local services, device networking and API access."
---

# Networking Fundamentals

Isolate the failing layer before changing firewall or network configuration.

## When to activate

Connection failures, local services, device networking and API access.

## Operating procedure

1. Map source, destination, protocol, hostname and port
2. Check link, addressing, routes, DNS and port reachability
3. Distinguish transport, TLS and application failures
4. Inspect certificates and proxies without exposing credentials
5. Apply narrow corrective change and verify security.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Failing layer is identified
- [ ] Private and public address scopes are understood
- [ ] TLS validation is not disabled
- [ ] Firewall changes are narrow and approved.

## Common failure modes

- Do not expose local services casually
- Do not disable certificate validation
- Ping failure alone does not prove service unreachable.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
