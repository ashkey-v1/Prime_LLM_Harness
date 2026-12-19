# Debugging and Troubleshooting: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Capture exact error, expected behavior, actual behavior and environment
2. Reproduce the failure with the smallest reliable test case
3. Form ranked hypotheses and identify observations that distinguish them
4. Change one relevant variable at a time and inspect logs safely
5. Fix the root cause, add a regression test and verify neighboring behavior.

## Verify

- [ ] Failure is reproduced or limitation stated
- [ ] Cause is supported by evidence
- [ ] Fix addresses cause and has a regression check
- [ ] Unrelated changes are not bundled.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
