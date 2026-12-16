# ESP32 Development: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Identify chip, board revision, flash and framework
2. Check pin capabilities, boot pins, voltage and peripheral conflicts
3. Create minimal build and verify flashing and serial logs
4. Add peripherals and networking incrementally with timeouts
5. Test disconnects, reboot, brownout and sustained operation.

## Verify

- [ ] Board and chip variant are correct
- [ ] Pin assignments respect constraints
- [ ] Credentials are not committed
- [ ] Reconnect and recovery paths are tested.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
