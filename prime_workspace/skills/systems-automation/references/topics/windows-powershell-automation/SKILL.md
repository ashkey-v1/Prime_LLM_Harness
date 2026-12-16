# PowerShell Automation

Use PowerShell structured objects and explicit error semantics; do not treat it as a text-only shell.

## Workflow
1. Identify PowerShell edition/version, host OS, execution context and target account.
2. Use approved cmdlets and object pipelines; avoid parsing formatted display output.
3. Validate parameters and canonicalize paths; handle spaces, Unicode and provider-specific paths.
4. Set error behavior intentionally; understand terminating versus non-terminating errors and check native process exit codes.
5. Use ShouldProcess/WhatIf for mutating functions and preview affected resources.
6. Avoid string-built commands and Invoke-Expression; pass arguments as arrays or structured parameters.
7. Handle cleanup with try/finally and ensure cancellation leaves state consistent.
8. Run parser/syntax validation and PSScriptAnalyzer where available; test in a disposable fixture.
9. Reopen the saved script, run a safe smoke test and verify actual postconditions.

## Rules
- Do not change machine-wide execution policy or system settings as a workaround.
- Avoid administrator sessions unless required and approved.
- Never suppress errors silently or log credentials.
- Do not delete system files or make broad recursive ACL changes.

## Quality gate
Correct shell/version; parameters validated; errors surfaced; dry-run accurate; least privilege; syntax/runtime checks pass.
