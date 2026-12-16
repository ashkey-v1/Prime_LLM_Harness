---
name: pcb-design
description: "Plan schematics, footprints, placement, routing, power integrity and manufacturing checks for practical circuit boards. Triggers on: PCB planning, schematic review, board layout, design-rule checks and fabrication preparation."
---

# PCB Design and Review

Create boards that are electrically correct, manufacturable, serviceable and safe.

## When to activate

PCB planning, schematic review, board layout, design-rule checks and fabrication preparation.

## Operating procedure

1. Define electrical requirements, interfaces, power budget and mechanical constraints
2. Select components and verify footprints and pinouts
3. Create readable schematic with power and protection
4. Place by functional blocks, current paths, thermal needs and connectors
5. Run ERC/DRC and inspect fabrication outputs.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Footprints match parts
- [ ] Power and protection are reviewed
- [ ] Clearance and trace widths meet constraints
- [ ] Gerbers, drill files and BOM are checked.

## Common failure modes

- Do not trust generic footprints blindly
- High-current nets need special treatment
- Do not fabricate before ERC/DRC review.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
