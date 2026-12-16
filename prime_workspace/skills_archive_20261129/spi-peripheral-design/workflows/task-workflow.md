# SPI Peripheral Design: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Read device timing diagrams
2. Set CPOL, CPHA, bit order and clock
3. Manage chip select and bus ownership
4. Validate command and response framing
5. Test shared bus devices at conservative speed.

## Verify

- [ ] Each device uses correct mode
- [ ] Chip-select timing meets datasheet
- [ ] Bus sharing is deterministic
- [ ] Signal integrity is verified.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
