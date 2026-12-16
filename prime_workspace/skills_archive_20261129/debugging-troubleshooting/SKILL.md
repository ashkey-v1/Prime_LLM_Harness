---
name: debugging-troubleshooting
description: "Diagnose failures through reproducible observations, hypothesis testing, isolation and verified fixes. Triggers on: Software, hardware, integrations or workflows behave incorrectly or inconsistently."
---

# Debugging and Troubleshooting

Find the cause rather than masking symptoms.

## When to activate

Software, hardware, integrations or workflows behave incorrectly or inconsistently.

## Operating procedure

1. Capture exact error, expected behavior, actual behavior and environment
2. Reproduce the failure with the smallest reliable test case
3. Form ranked hypotheses and identify observations that distinguish them
4. Change one relevant variable at a time and inspect logs safely
5. Fix the root cause, add a regression test and verify neighboring behavior.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Failure is reproduced or limitation stated
- [ ] Cause is supported by evidence
- [ ] Fix addresses cause and has a regression check
- [ ] Unrelated changes are not bundled.

## Common failure modes

- Do not change several settings randomly
- Preserve data and evidence before resets
- Do not call a workaround a root-cause fix.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
