---
name: prompt-engineering
description: "Design clear task instructions, context boundaries, output contracts and evaluation prompts for language models. Triggers on: Prompt design, structured outputs, model behavior tuning and task reliability."
---

# Prompt Engineering

Use explicit goals, constraints, examples and checks rather than vague verbosity.

## When to activate

Prompt design, structured outputs, model behavior tuning and task reliability.

## Operating procedure

1. Define task and success criteria
2. Provide relevant context and source boundaries
3. Specify output structure and prohibited assumptions
4. Add examples only when they clarify behavior
5. Evaluate on representative and adversarial cases.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Prompt is testable
- [ ] Context is relevant
- [ ] Output schema is unambiguous
- [ ] Failures are measured across cases.

## Common failure modes

- Do not assume a prompt guarantees compliance
- Avoid bloated instructions
- Do not place secrets in prompts unnecessarily.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
