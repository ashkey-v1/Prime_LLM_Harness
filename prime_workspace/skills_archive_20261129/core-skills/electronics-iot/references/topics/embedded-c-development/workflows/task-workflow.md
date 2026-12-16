# Embedded C Development: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Identify MCU, clock, toolchain, memory map and board constraints
2. Define peripheral ownership, pin mapping, timing and interrupt priorities
3. Use fixed-width types, explicit units and bounded buffers
4. Keep interrupt handlers short and defer noncritical work
5. Handle watchdogs, brownouts, timeouts and invalid sensor data.

## Verify

- [ ] Memory and buffer bounds are explicit
- [ ] Shared interrupt state is safe
- [ ] Timing assumptions are measured
- [ ] Fault behavior is defined.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
