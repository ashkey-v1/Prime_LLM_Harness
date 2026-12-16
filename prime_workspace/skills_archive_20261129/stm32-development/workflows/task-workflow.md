# STM32 Development: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Identify MCU family and board
2. Verify clock tree and pin alternate functions
3. Configure peripheral and DMA ownership
4. Build and flash a minimal test
5. Measure timing and validate error recovery.

## Verify

- [ ] Clock assumptions are correct
- [ ] Pin mux is verified
- [ ] DMA buffers and cache behavior are safe
- [ ] Build and flashing are reproducible.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
