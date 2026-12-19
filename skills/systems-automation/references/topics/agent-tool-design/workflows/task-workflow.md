# Agent and Tool Design: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Define one purpose and strict argument schema per tool
2. Separate read from write actions
3. Validate inputs and outputs
4. Enforce permissions in host code
5. Add timeouts, idempotency and tests for misuse.

## Verify

- [ ] Tool contracts are narrow
- [ ] Host enforces permissions
- [ ] Errors are structured
- [ ] Side effects are auditable.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
