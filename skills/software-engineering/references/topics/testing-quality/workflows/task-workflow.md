# Testing and Quality Engineering: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Identify critical behaviors, invariants and failure modes
2. Select unit, integration, system or manual tests appropriate to risk
3. Cover normal paths, boundaries, invalid input, permissions and recovery
4. Use deterministic fixtures and isolate external services
5. Run targeted tests then broader suites and report scope accurately.

## Verify

- [ ] Tests assert behavior
- [ ] Important edge cases and permissions are covered
- [ ] Failures are not hidden
- [ ] Results identify command and scope.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
