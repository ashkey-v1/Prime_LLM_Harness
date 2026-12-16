# Software Architecture: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Identify responsibilities, users, runtime boundaries and constraints
2. Map existing modules and data flows before proposing changes
3. Define interfaces, ownership, failure boundaries and configuration
4. Compare alternatives using complexity, reliability, privacy and maintainability
5. Plan incremental migration with compatibility, rollback and decision notes.

## Verify

- [ ] Every component has a clear responsibility
- [ ] Dependencies flow in an understandable direction
- [ ] Failure and recovery are considered
- [ ] No infrastructure is added without a concrete need.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
