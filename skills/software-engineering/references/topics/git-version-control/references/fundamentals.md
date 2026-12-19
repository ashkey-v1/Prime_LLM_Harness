# Git Fundamentals

## Repository state
Git tracks committed snapshots plus staged, unstaged, untracked and ignored files. Inspect each category before destructive operations. A clean working tree does not mean ignored data is backed up.

## Change lifecycle
Keep commits focused and explain intent. Stage explicit paths; inspect the staged diff and status before commit. Review generated files and secrets carefully.

## Collaboration
Branches isolate work; merges preserve histories; rebases rewrite commits and should be used with care on shared branches. Resolve conflicts by understanding both changes, not by choosing one side wholesale.

## Recovery
Use status, log, reflog and diff to understand recoverable state. Prefer reversible recovery steps. Reset, clean, force-push and history rewriting can destroy or disrupt work and require explicit approval.
