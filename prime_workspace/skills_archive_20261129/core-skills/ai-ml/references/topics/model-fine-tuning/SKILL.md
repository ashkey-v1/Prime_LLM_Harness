---
name: model-fine-tuning
description: "Plan safe, reproducible model adaptation with curated data, training objectives and evaluation against held-out tasks. Triggers on: LoRA, supervised fine-tuning and domain adaptation research."
---

# Model Fine-Tuning

Establish a strong baseline and prove that adaptation improves target behavior.

## When to activate

LoRA, supervised fine-tuning and domain adaptation research.

## Operating procedure

1. Define capability gap and adaptation objective
2. Audit data rights, quality and leakage
3. Choose method and compute budget
4. Train with held-out validation and checkpointing
5. Evaluate generalization, regressions and rollback.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Training data is traceable
- [ ] Validation is held out
- [ ] Baseline comparison is fair
- [ ] Regression and rollback are tested.

## Common failure modes

- Do not train on private data without clear authorization
- Avoid test leakage
- Do not assume fine-tuning adds factual knowledge reliably.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
