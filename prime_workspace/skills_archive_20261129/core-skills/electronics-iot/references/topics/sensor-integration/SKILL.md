---
name: sensor-integration
description: "Select, wire, read and calibrate sensors while accounting for electrical limits, noise, accuracy and environmental effects. Triggers on: Temperature, humidity, pressure, motion, light, distance and other sensor projects."
---

# Sensor Integration and Calibration

Turn raw measurements into trustworthy data with documented uncertainty.

## When to activate

Temperature, humidity, pressure, motion, light, distance and other sensor projects.

## Operating procedure

1. Read datasheet for supply, interface, range, accuracy and timing
2. Check voltage, pull-ups, wiring, grounding and decoupling
3. Confirm raw communication before conversions
4. Apply correct units and calibration only when justified
5. Compare against reference and handle stale or implausible readings.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Electrical ratings are respected
- [ ] Units and formulas are correct
- [ ] Calibration reference is documented
- [ ] Invalid readings cannot appear valid.

## Common failure modes

- Resolution is not accuracy
- Avoid over-filtering
- Do not assume breakout boards include all circuitry.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
