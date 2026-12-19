# Backend and API Development: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Define resources, operations, schemas and error semantics
2. Validate inputs and authorize sensitive operations at boundaries
3. Separate business logic from transport and persistence
4. Set timeouts, bounded retries, idempotency and rate limits
5. Test success, invalid input, authorization and downstream failure.

## Verify

- [ ] API contracts are documented
- [ ] Authentication and authorization are distinct
- [ ] Errors do not leak internals
- [ ] Retries cannot duplicate actions.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
