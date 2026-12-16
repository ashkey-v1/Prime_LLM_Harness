---
name: git-version-control
description: "Manage source history, branches, reviews and safe collaboration using clear, recoverable Git workflows. Triggers on: Commits, branching, merging, conflict resolution, history inspection and repository hygiene."
---

# Git and Version Control

Preserve recoverability and make changes easy to review.

## When to activate

Commits, branching, merging, conflict resolution, history inspection and repository hygiene.

## Operating procedure

1. Inspect repository status, branch, remotes and uncommitted work
2. Understand requested change and avoid unrelated edits
3. Stage only intended files and inspect staged diff
4. Resolve conflicts by understanding both sides
5. Verify status and summarize commits and remaining work.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] No user changes are overwritten
- [ ] Diffs contain intended modifications
- [ ] Conflict resolutions preserve behavior
- [ ] Destructive history operations require approval.

## Common failure modes

- Do not force-push or reset shared history casually
- Do not commit secrets
- Never assume a clean tree without checking.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
