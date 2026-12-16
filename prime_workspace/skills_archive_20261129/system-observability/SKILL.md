---
name: system-observability
description: "Use logs, metrics, traces and health signals to understand system behavior and detect failures early. Triggers on: Services, background processes, local assistant runtimes and production diagnostics."
---

# System Observability

Instrument useful signals while minimizing sensitive data.

## When to activate

Services, background processes, local assistant runtimes and production diagnostics.

## Operating procedure

1. Define service-level indicators
2. Choose structured logs and useful metrics
3. Correlate requests without exposing personal data
4. Add health and readiness checks
5. Use alerts tied to actionable conditions.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Signals map to user impact
- [ ] Logs are structured
- [ ] Sensitive payloads are redacted
- [ ] Alerts are actionable.

## Common failure modes

- Do not log secrets or full private messages
- Avoid noisy alerts
- Do not treat process-up as service-ready.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
