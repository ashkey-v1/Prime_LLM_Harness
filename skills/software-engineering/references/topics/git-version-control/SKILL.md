---
name: git-version-control
description: Inspect and manage Git history, branches, diffs, merges and recovery with safe, reviewable workflows.
---

# Git and Version Control

Preserve recoverability and make every change easy to inspect. Never assume the working tree is clean.

## Workflow
1. Inspect repository root, current branch, status, staged/unstaged diff, untracked files and remotes.
2. Identify user-owned/uncommitted changes; do not overwrite, reset or stage them indiscriminately.
3. Keep the task scoped. Stage only intended files and inspect the staged diff before committing.
4. Resolve conflicts by understanding both versions and preserving intended behavior; inspect the result after markers are removed.
5. Before merge/rebase/cherry-pick, confirm branch state and recovery point.
6. Verify tests/build as appropriate, then inspect status and final diff.
7. Summarize commits, changed files and remaining uncommitted work.

## Safety
- Never force-push, reset hard, clean untracked files, rewrite shared history or delete branches without explicit approval.
- Do not commit secrets, credentials, local databases, generated artifacts or unrelated user files.
- Do not use git checkout/restore as a generic way to discard unknown changes.
- A commit is not a backup of untracked or ignored data.

## Selective references
- `references/fundamentals.md` — staging, commits and history model.
