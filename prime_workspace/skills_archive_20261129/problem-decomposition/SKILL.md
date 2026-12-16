---
name: problem-decomposition
description: "Break ambiguous or complex goals into bounded subproblems, dependencies, milestones and verifiable outcomes. Triggers on: Use when a request has multiple stages, hidden dependencies, competing constraints or an unclear route to completion."
---

# Problem Decomposition

Convert the requested outcome into a tractable plan without losing the user's actual goal.

## When to activate

Use when a request has multiple stages, hidden dependencies, competing constraints or an unclear route to completion.

## Operating procedure

1. Restate the requested outcome and explicit constraints; separate facts, assumptions and unknowns.
2. Identify deliverables and define observable completion criteria for each.
3. Decompose work until each task has one clear action and a checkable result.
4. Map dependencies, parallel work, risks and decisions that require user input.
5. Choose the smallest useful plan; execute one stage at a time and revise when evidence changes.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Distinguish observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Every task contributes to a stated deliverable.
- [ ] Dependencies are ordered and no prerequisite is silently skipped.
- [ ] Assumptions and unresolved decisions are visible.
- [ ] The plan is proportionate; unnecessary ceremony is removed.

## Common failure modes

- Do not confuse a long checklist with a good plan.
- Do not invent requirements or ask the user to repeat known context.
- Do not continue a plan after new evidence invalidates it.

## Reference routing

- Read `references/fundamentals.md` for concepts, decision criteria and implementation guidance.
- Read `references/failure-modes.md` when diagnosing errors, edge cases or unsafe assumptions.
- Read `workflows/task-workflow.md` for a repeatable task sequence.
- Use `examples/worked-example.md` only as a learning example; adapt it to the user's actual requirements.
- Use `tests/validation-checklist.md` to verify the result. Do not claim checks were run unless they were.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and ask for approval where required.
