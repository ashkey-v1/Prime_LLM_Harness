# Automation Workflow Design: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Describe trigger, inputs, outputs and failure consequences
2. Separate read-only from modifying or sending steps
3. Make operations idempotent and define retry limits
4. Add checkpoints, logs, timeouts and recovery
5. Test duplicate triggers, partial failure and cancellation.

## Verify

- [ ] Scope and ownership are clear
- [ ] Retries cannot duplicate side effects
- [ ] Sensitive data is minimized in logs
- [ ] Approval gates cannot be bypassed.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
