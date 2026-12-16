# Quick Start — Systems & Automation

- Use for OS/runtime operations, networking, APIs, integrations, storage, containers and bounded automation.
- Identify the target, current state, trust boundary, data flow and exact intended outcome before acting.
- Prefer read-only inspection first. Choose the narrowest supported tool and least privilege.
- Discuss material choices such as local/cloud, provider, authentication, data retention or deployment model before committing.
- Make workflows idempotent, observable, bounded and recoverable; include timeouts, cancellation and rollback.
- Follow PRIME's approval controls for writes, external transfers, installs, configuration changes and irreversible actions.
- **After creating or editing scripts/configuration, reopen every changed file, validate syntax/schema, run safe tests or dry-runs, inspect logs and verify actual postconditions.**
- Never claim a change succeeded merely because a command returned exit code zero.
