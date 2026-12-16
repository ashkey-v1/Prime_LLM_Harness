---
name: llm-evaluation
description: "Measure model quality across task accuracy, instruction following, latency, robustness and resource use. Triggers on: Comparing local models, prompt changes, tool use and model upgrades."
---

# LLM Evaluation

Use representative tasks and separate quality from speed metrics.

## When to activate

Comparing local models, prompt changes, tool use and model upgrades.

## Operating procedure

1. Define task taxonomy and scoring rubric
2. Build fixed representative test set
3. Record model, prompt, settings and hardware
4. Score correctness, calibration and failure types
5. Compare variants with repeated runs and confidence intervals where useful.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Test set reflects real use
- [ ] Scoring rubric is explicit
- [ ] Model and settings are recorded
- [ ] Quality and latency are separate.

## Common failure modes

- Do not judge by a few cherry-picked prompts
- Avoid changing test set mid-comparison
- Do not conflate fluent output with correctness.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
