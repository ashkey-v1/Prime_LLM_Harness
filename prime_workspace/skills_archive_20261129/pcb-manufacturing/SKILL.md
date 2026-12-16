---
name: pcb-manufacturing
description: "Prepare fabrication and assembly outputs with stackup, tolerances, solder mask, drill and BOM requirements. Triggers on: Sending PCB designs to fabrication or assembly houses."
---

# PCB Manufacturing Preparation

Ensure the manufacturing package matches the actual board revision and supplier capabilities.

## When to activate

Sending PCB designs to fabrication or assembly houses.

## Operating procedure

1. Confirm board outline and stackup
2. Check clearances, annular rings and drill sizes
3. Review solder mask, silkscreen and copper rules
4. Generate Gerbers, drills, BOM and placement files
5. Inspect outputs in an independent viewer.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] All outputs share the same revision
- [ ] Supplier constraints are met
- [ ] BOM and footprints match
- [ ] Independent CAM review is complete.

## Common failure modes

- Do not fabricate stale exports
- Avoid silkscreen over pads
- Confirm units and origin conventions.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
